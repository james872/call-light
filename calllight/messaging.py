"""
ZeroMQ full-mesh messaging.

Every station binds one PUB socket and connects a SUB socket to
every discovered peer. There is no relaying and no duplicate
suppression - on a single LAN every station hears every other
station directly. See ADR 0001.

Wire format: one JSON object per message.

    {
        "protocol":      int   protocol version
        "type":          str   CALL | CLEAR | HEARTBEAT
        "station_id":    str   sender's Station ID
        "display_name":  str   sender's Display Name
        "state":         str   sender's current state
        "counter":       int   state version counter
        "state_origin":  str   station id that produced the state version
        "stations":      list  currently-online station endpoints
    }
"""

from __future__ import annotations

import json
import ipaddress
import queue
import threading
import time

import zmq

from .constants import EVENT_CALL
from .constants import EVENT_CLEAR
from .constants import HEARTBEAT_INTERVAL_S
from .constants import MSG_HEARTBEAT
from .constants import PEER_RECONNECT_INTERVAL_S
from .constants import PROTOCOL_VERSION


class Messaging:
    """
    The messaging layer for one station.
    """

    def __init__(self, calllight) -> None:

        self.app = calllight

        self.context = zmq.Context.instance()

        self.pub = self.context.socket(zmq.PUB)

        self.sub = self.context.socket(zmq.SUB)
        self.sub.setsockopt(zmq.SUBSCRIBE, b"")

        #
        # Endpoints we have already connected to.
        #

        self.endpoints: set[str] = set()
        self.endpoint_lock = threading.Lock()
        self.connection_requests: queue.Queue[tuple[str, bool]] = queue.Queue()
        self.send_requests: queue.Queue[dict] = queue.Queue()
        self.address_lock = threading.Lock()
        self.local_address: str | None = None
        self.reconnect_attempts: dict[str, float] = {}

    def start(self) -> None:
        """
        Bind the PUB socket and start the receive and heartbeat loops.
        """

        port = self.app.config.messaging_port

        self.pub.bind("tcp://*:%d" % port)

        self.app.transport = self

        threading.Thread(
            target=self._receive_loop,
            name="messaging-receive",
            daemon=True,
        ).start()

        threading.Thread(
            target=self._send_loop,
            name="messaging-send",
            daemon=True,
        ).start()

        threading.Thread(
            target=self._heartbeat_loop,
            name="messaging-heartbeat",
            daemon=True,
        ).start()

        self.app.logger.info("Messaging started on port %d", port)

    def connect_peer(self, address: str, port: int) -> None:
        """
        Connect the SUB socket to a newly discovered peer.

        The receive thread owns the SUB socket, so this method queues the
        connection rather than touching that socket from a discovery thread.
        """

        endpoint = "tcp://%s:%d" % (address, port)

        with self.endpoint_lock:

            if endpoint in self.endpoints:
                return

            self.endpoints.add(endpoint)

            self.connection_requests.put((endpoint, False))

        self.app.logger.info("Connecting to peer at %s", endpoint)

    #
    # Sending
    #

    def set_local_address(self, address: str | None) -> None:
        """Update the Wi-Fi address advertised in the peer roster.

        This is called by the background connectivity watcher. Keeping it
        cached means a Call or Clear never waits for an ``nmcli`` subprocess
        before it can be sent to the other stations.
        """

        with self.address_lock:
            self.local_address = address

    def _message(self, msg_type: str, source: str | None = None) -> dict:

        with self.address_lock:
            address = self.local_address

        with self.app.lock:

            message = {

                "protocol": PROTOCOL_VERSION,
                "type": msg_type,
                "station_id": self.app.station_id,
                "display_name": self.app.display_name,
                "state": self.app.state,
                "counter": self.app.state_counter,
                "state_origin": self.app.state_origin,
                "stations": self.app.station_announcements(address),

            }

            if source is not None:
                message["source"] = source

            return message

    def _send(self, message: dict) -> None:

        # The send thread owns the PUB socket; Web, GPIO, and heartbeat
        # threads only enqueue messages.
        self.send_requests.put(message)

    def _send_loop(self) -> None:
        """Send queued messages from the single PUB-socket owner thread."""

        while self.app.running:

            try:
                message = self.send_requests.get(timeout=0.5)
            except queue.Empty:
                continue

            try:
                self.pub.send_string(json.dumps(message))
            except zmq.ZMQError as error:
                self.app.logger.warning("Could not send peer message: %s", error)

    def broadcast_event(self, event_type: str, source: str) -> None:
        """
        Broadcast a locally generated CALL or CLEAR event.
        """

        self._send(self._message(event_type, source))

    def _heartbeat_loop(self) -> None:

        while self.app.running:

            self._retry_offline_peers()
            self._send(self._message(MSG_HEARTBEAT))

            time.sleep(HEARTBEAT_INTERVAL_S)

    def _retry_offline_peers(self) -> None:
        """Recreate stale subscriptions to peers whose heartbeat timed out.

        In a PUB/SUB mesh the receiver owns the connection to a peer's PUB
        socket. A Pi power cycle can leave that old subscription unusable even
        after the peer has rebound the same address. Explicitly disconnecting
        and reconnecting makes the returned station visible without requiring
        the other stations to restart.
        """

        now = time.monotonic()

        for address, port in self.app.offline_peer_endpoints():

            endpoint = "tcp://%s:%d" % (address, port)

            with self.endpoint_lock:

                previous_attempt = self.reconnect_attempts.get(endpoint)

                if (
                    previous_attempt is not None
                    and now - previous_attempt < PEER_RECONNECT_INTERVAL_S
                ):
                    continue

                self.reconnect_attempts[endpoint] = now

                if endpoint not in self.endpoints:
                    self.endpoints.add(endpoint)

                self.connection_requests.put((endpoint, True))

            self.app.logger.info(
                "Retrying connection to offline peer at %s", endpoint
            )

    #
    # Receiving
    #

    def _receive_loop(self) -> None:

        poller = zmq.Poller()
        poller.register(self.sub, zmq.POLLIN)

        while self.app.running:

            self._apply_connection_requests()

            if not poller.poll(timeout=500):
                continue

            try:

                message = json.loads(self.sub.recv_string())

                self._handle(message)

            except (ValueError, KeyError) as error:

                self.app.logger.warning(
                    "Ignoring malformed message: %s", error
                )

    def _apply_connection_requests(self) -> None:
        """Apply queued SUB changes from the socket-owning receive thread."""

        while True:

            try:
                endpoint, reconnect = self.connection_requests.get_nowait()
            except queue.Empty:
                return

            if reconnect:
                self.sub.disconnect(endpoint)

            self.sub.connect(endpoint)

    def _handle(self, message: dict) -> None:

        station_id = message["station_id"]

        #
        # Our own messages can arrive if discovery ever connects
        # us to ourselves. Ignore them.
        #

        if station_id == self.app.station_id:
            return

        protocol = message["protocol"]

        if protocol != PROTOCOL_VERSION:

            #
            # Incompatible peer: record that we saw it (so the web
            # UI can flag it) but ignore the content entirely.
            #

            self.app.record_peer(
                station_id,
                display_name=message.get("display_name", station_id[:8]),
                last_seen=time.monotonic(),
                protocol_version=protocol,
            )

            return

        self.app.record_peer(
            station_id,
            display_name=message["display_name"],
            last_seen=time.monotonic(),
            protocol_version=protocol,
            state=message["state"],
        )

        self._connect_announced_stations(message.get("stations", []))

        msg_type = message["type"]

        if msg_type in (EVENT_CALL, EVENT_CLEAR):

            self.app.apply_event(
                msg_type,
                message["counter"],
                message["state_origin"],
                message["display_name"],
                message.get("source", "unknown"),
            )

        elif msg_type == MSG_HEARTBEAT:

            self.app.apply_heartbeat_state(
                message["state"],
                message["counter"],
                message["state_origin"],
                station_id,
                message["display_name"],
            )

    def _connect_announced_stations(self, stations) -> None:
        """Record and connect to valid endpoints advertised by a live peer.

        Roster entries repair connection paths, but do not update liveness.
        Only a direct heartbeat from a station updates its ``last_seen`` time;
        otherwise stale roster entries can keep an offline station shown as
        online indefinitely as they circulate around the mesh.
        """

        if not isinstance(stations, list):
            return

        for station in stations:

            if not isinstance(station, dict):
                continue

            station_id = station.get("station_id")
            display_name = station.get("display_name")
            address = station.get("address")
            port = station.get("messaging_port")

            if (
                not isinstance(station_id, str)
                or station_id == self.app.station_id
                or not isinstance(display_name, str)
                or not isinstance(address, str)
            ):
                continue

            try:
                parsed_address = ipaddress.ip_address(address)
                port = int(port)
            except (TypeError, ValueError):
                continue

            if parsed_address.is_loopback or not 1 <= port <= 65535:
                continue

            self.app.record_peer(
                station_id,
                display_name=display_name,
                address=address,
                messaging_port=port,
            )
            self.connect_peer(address, port)

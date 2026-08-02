from __future__ import annotations

import threading
import time
import unittest
import queue
from types import SimpleNamespace
from unittest.mock import Mock

try:
    from calllight.application import CallLight
    from calllight.constants import PROTOCOL_VERSION
    from calllight.messaging import Messaging
except ModuleNotFoundError:
    CallLight = None
    Messaging = None
    PROTOCOL_VERSION = None


@unittest.skipUnless(
    CallLight is not None,
    "Call Light runtime dependencies are not installed",
)
class MeshRecoveryTests(unittest.TestCase):

    def test_station_roster_contains_only_reachable_peers(self) -> None:
        app = object.__new__(CallLight)
        app.lock = threading.RLock()
        app.station_id = "station-a"
        app.display_name = "Alpha"
        app.config = SimpleNamespace(messaging_port=5555)
        app.peers = {
            "station-b": {
                "display_name": "Bravo",
                "address": "192.168.50.102",
                "messaging_port": 5555,
                "last_seen": time.monotonic(),
                "protocol_version": PROTOCOL_VERSION,
                "state": "IDLE",
            },
            "station-c": {
                "display_name": "Charlie",
                "address": "192.168.50.103",
                "messaging_port": 5555,
                "last_seen": time.monotonic() - 60,
                "protocol_version": PROTOCOL_VERSION,
                "state": "IDLE",
            },
        }

        self.assertEqual(
            app.station_announcements("192.168.50.101"),
            [
                {
                    "station_id": "station-a",
                    "display_name": "Alpha",
                    "address": "192.168.50.101",
                    "messaging_port": 5555,
                },
                {
                    "station_id": "station-b",
                    "display_name": "Bravo",
                    "address": "192.168.50.102",
                    "messaging_port": 5555,
                },
            ],
        )

    def test_received_roster_connects_only_valid_remote_endpoints(self) -> None:
        messaging = object.__new__(Messaging)
        messaging.app = SimpleNamespace(station_id="station-a")
        messaging.app.record_peer = Mock()
        messaging.connect_peer = Mock()

        messaging._connect_announced_stations(
            [
                {
                    "station_id": "station-b",
                    "display_name": "Bravo",
                    "address": "192.168.50.102",
                    "messaging_port": 5555,
                },
                {
                    "station_id": "station-a",
                    "display_name": "Alpha",
                    "address": "192.168.50.101",
                    "messaging_port": 5555,
                },
                {
                    "station_id": "loopback",
                    "display_name": "Bad",
                    "address": "127.0.0.1",
                    "messaging_port": 5555,
                },
                {
                    "station_id": "bad-port",
                    "display_name": "Bad",
                    "address": "192.168.50.104",
                    "messaging_port": 0,
                },
            ]
        )

        messaging.app.record_peer.assert_called_once_with(
            "station-b",
            display_name="Bravo",
            address="192.168.50.102",
            messaging_port=5555,
        )
        messaging.connect_peer.assert_called_once_with("192.168.50.102", 5555)

    def test_messages_use_the_cached_address_without_reading_network(self) -> None:
        messaging = object.__new__(Messaging)
        messaging.address_lock = threading.Lock()
        messaging.local_address = None
        messaging.app = SimpleNamespace(
            lock=threading.RLock(),
            station_id="station-a",
            display_name="Alpha",
            state="IDLE",
            state_counter=4,
            state_origin="station-a",
            station_announcements=Mock(return_value=[]),
        )

        messaging.set_local_address("192.168.50.101")
        message = messaging._message("CALL")

        messaging.app.station_announcements.assert_called_once_with(
            "192.168.50.101"
        )
        self.assertEqual(message["stations"], [])

    def test_offline_peer_reconnect_is_rate_limited(self) -> None:
        messaging = object.__new__(Messaging)
        messaging.endpoint_lock = threading.Lock()
        messaging.endpoints = {"tcp://192.168.50.102:5555"}
        messaging.reconnect_attempts = {}
        messaging.connection_requests = queue.Queue()
        messaging.app = SimpleNamespace(
            offline_peer_endpoints=Mock(
                return_value=[("192.168.50.102", 5555)]
            ),
            logger=Mock(),
        )

        messaging._retry_offline_peers()
        messaging._retry_offline_peers()

        self.assertEqual(
            messaging.connection_requests.get_nowait(),
            ("tcp://192.168.50.102:5555", True),
        )
        self.assertTrue(messaging.connection_requests.empty())


if __name__ == "__main__":
    unittest.main()

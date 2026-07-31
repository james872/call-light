"""
Station identity.

The protocol identifies stations only by Station ID. On Raspberry Pi
hardware, the ID is a deterministic UUID derived from wlan0's permanent
MAC address. This makes cloned production images safe: every physical
station receives its own identity at startup. Hostname plays no protocol
role.
"""

from __future__ import annotations

import logging
import re
import uuid
from pathlib import Path

from .constants import STATION_ID_FILE


WLAN0_MAC_FILE = Path("/sys/class/net/wlan0/address")


def _wlan0_mac() -> str | None:
    """Return wlan0's canonical MAC address, if it is available."""

    try:
        mac = WLAN0_MAC_FILE.read_text().strip().lower()
    except OSError:
        return None

    if not re.fullmatch(r"[0-9a-f]{2}(?::[0-9a-f]{2}){5}", mac):
        return None

    return mac


def _mac_station_id(mac: str) -> str:
    """Create a stable UUID without exposing the MAC address on the wire."""

    return str(uuid.uuid5(uuid.NAMESPACE_URL, "call-light:wlan0:%s" % mac))


def default_hostname() -> str:
    """Return this station's factory-default hostname from its wlan0 MAC."""

    mac = _wlan0_mac()

    if mac is None:
        raise RuntimeError("Could not read the Wi-Fi MAC address")

    return "call-%s" % mac.replace(":", "")[-6:]


def get_station_id(path: Path = STATION_ID_FILE) -> str:
    """
    Return the hardware-derived Station ID, falling back to a persisted UUID.

    On a Raspberry Pi, a deterministic UUID is derived from wlan0's MAC at
    every startup. If an image contained another station's old identity file,
    it is replaced. Development machines without wlan0 retain the previous
    generated-and-persisted UUID behaviour.

    Returns
    -------
    str
        The Station ID.
    """

    logger = logging.getLogger("call-light")

    mac = _wlan0_mac()

    if mac is not None:

        station_id = _mac_station_id(mac)

        try:

            persisted = path.read_text().strip() if path.exists() else ""

            if persisted != station_id:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(station_id + "\n")
                logger.info("Derived Station ID from wlan0 MAC: %s", station_id)

        except OSError:

            logger.warning(
                "Could not persist MAC-derived Station ID to %s", path
            )

        return station_id

    if path.exists():

        station_id = path.read_text().strip()

        if station_id:
            return station_id

    station_id = str(uuid.uuid4())

    try:

        path.parent.mkdir(parents=True, exist_ok=True)

        path.write_text(station_id + "\n")

        logger.info("Generated new Station ID: %s", station_id)

    except OSError:

        logger.warning(
            "Could not persist Station ID to %s - using ephemeral ID %s",
            path,
            station_id,
        )

    return station_id

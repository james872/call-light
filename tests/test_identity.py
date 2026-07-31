from __future__ import annotations

import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from calllight.identity import default_hostname
from calllight.identity import get_station_id


class StationIdentityTests(unittest.TestCase):

    def test_wlan0_mac_replaces_a_cloned_identity(self) -> None:
        mac = "b8:27:eb:99:59:ee"
        expected = str(
            uuid.uuid5(uuid.NAMESPACE_URL, "call-light:wlan0:%s" % mac)
        )

        with tempfile.TemporaryDirectory() as directory:
            identity_file = Path(directory) / "station-id"
            identity_file.write_text("copied-station-id\n")

            with patch("calllight.identity._wlan0_mac", return_value=mac):
                self.assertEqual(get_station_id(identity_file), expected)

            self.assertEqual(identity_file.read_text(), expected + "\n")

    def test_development_machine_keeps_persisted_identity(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            identity_file = Path(directory) / "station-id"
            identity_file.write_text("development-id\n")

            with patch("calllight.identity._wlan0_mac", return_value=None):
                self.assertEqual(get_station_id(identity_file), "development-id")

    def test_default_hostname_uses_the_mac_suffix(self) -> None:
        with patch(
            "calllight.identity._wlan0_mac",
            return_value="b8:27:eb:99:59:ee",
        ):
            self.assertEqual(default_hostname(), "call-9959ee")

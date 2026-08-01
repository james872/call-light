# Call Light

Call Light is a peer-to-peer visual call system for live musicians. Each
station is a Raspberry Pi with a pushbutton and LED. Pressing **Call** or
**Clear** at one station updates every station on the same network; there is
no master controller.

## Production deployment

The production image is the normal way to deploy Call Light. Download the image below and flash it to and SD Card using raspberry Pi imager.  Once you have installed the production image you can use the 'check for updates' feature in the Web UI to upgrade to the latest release.

**Production image:** [V1.2.0](https://yourcloud.duckdns.org/s/R4KNdyLzjWkoPMi)

### What you need

- Raspberry Pi Zero W or a compatible Raspberry Pi with Wi-Fi
- 4 GB or larger microSD card
- Momentary pushbutton between BCM GPIO 17 and ground
- LED with a suitable current-limiting resistor on BCM GPIO 27 (220 Ohm for standard 2v LED)
- 5 V USB power supply
- Phone or computer for first-time Wi-Fi setup

### First-time setup

1. Flash the v1.2.0 production image to the microSD card and boot the Pi.
2. A new image contains no saved Wi-Fi networks, so the station enters setup
   mode automatically. The LED shows three short flashes followed by a pause.
3. Connect a phone or computer to the station's open setup network:
   `call-<last-six-hex-digits-of-wlan0-MAC>`.
4. Open [http://192.168.2.1:8080](http://192.168.2.1:8080).
5. Add the venue Wi-Fi network, set the station name, and reboot when the Web
   UI asks you to. The station joins the highest-priority saved network it can
   find.
6. Repeat for every station.

If the image enables SSH, change its default account password before putting a
station into service.

The default Pi hostname is `call-<last-six-hex-digits-of-wlan0-MAC>`. Changing
the station name in the Web UI changes the hostname to `call-<station-name>`
(lowercase, with unsupported characters replaced by hyphens).

## Setup and recovery mode

A station enters setup mode in any of these cases:

- It starts with no saved Wi-Fi networks.
- **Start setup mode** is selected in the Web UI.
- The physical button is held for at least 10 seconds while the service is
  running.

Setup mode creates the `call-<MAC-suffix>` Wi-Fi network at
`192.168.2.1:8080`. Hold the physical button for 10 seconds in setup mode to
leave it and restart the station.

## Using the Web UI

On the venue network, open `http://<station-IP>:8080`. The Web UI provides:

- **Call** and **Clear** controls with live station status.
- A station list, peer health, and the latest 10 events. Each call or clear
  records whether it came from the Web UI or a physical button.
- Station name, flash rate, and a logarithmic LED-brightness slider for useful
  low-light adjustment as well as full output.
- Saved Wi-Fi networks, priority ordering, and current network details.
- Setup mode, reboot, and per-station software update controls.
- **Restore defaults**, which restores the MAC-based default hostname, clears
  all saved Wi-Fi networks, sets the flash rate to 200 ms, and sets brightness
  to 100%. The station restarts and returns to setup mode.

## Station identity and discovery

Each station derives its identity from its physical `wlan0` MAC address at
startup. This means an image can be copied to many Pis without creating
duplicate station IDs.

Stations discover one another with mDNS and exchange events directly over the
same Wi-Fi LAN. The network must allow client-to-client traffic and multicast
mDNS; guest networks that isolate Wi-Fi clients will prevent discovery.
Each Call, Clear, and heartbeat also carries the currently reachable station
endpoints, helping a station rejoin the mesh after a power loss or Wi-Fi
reconnection. Internet access is not required once stations are configured.

## Updates

In the Web UI, select **Check for updates**, then **Update** on each station.
The station is temporarily offline while it installs the selected release and
restarts.

Release tags and the root `VERSION` file must match exactly. Create a new tag
for every release; never move a published tag.

## Recovery or developer installation

For a station with Internet access, install or repair from a terminal with:

```bash
curl -fsSL https://raw.githubusercontent.com/james872/call-light/main/deploy/install-pi.sh | sudo bash
```

The installer installs system and Python dependencies, checks out the project,
and restarts `call-light.service`. Check its status or live logs with:

```bash
systemctl status call-light.service
journalctl -u call-light.service -f
```

`deploy/firstrun.sh` is available for Raspberry Pi Imager online provisioning.
It needs Wi-Fi and Internet access on first boot, so the offline-ready
production image remains the preferred deployment method.

## Production image checklist

- Build from the v1.2.0 release tag with a matching `VERSION` file.
- Enable `call-light.service`.
- Do not include saved NetworkManager Wi-Fi profiles.
- Verify setup mode, Wi-Fi joining, peer discovery, Call/Clear, and restore
  defaults on real hardware before publishing the image.

## License

MIT License

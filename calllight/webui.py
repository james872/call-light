"""
Flask Web UI.

The web button is a full virtual button: it goes through exactly
the same press handling as the hardware button, so the sound desk
can raise and clear Calls like anyone on stage.
"""

from __future__ import annotations

from pathlib import Path
import subprocess
import threading
import time

from flask import Flask
from flask import jsonify
from flask import render_template
from flask import request

from . import updater
from .network import NetworkManager


TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"


def create_web_app(calllight, network: NetworkManager | None = None) -> Flask:
    """
    Create the Flask application.
    """

    app = Flask(
        __name__,
        template_folder=str(TEMPLATE_DIR),
    )
    network = network or NetworkManager(calllight.logger)

    @app.route("/")
    def index():

        return render_template(
            "index.html",
            status=calllight.status(),
        )

    @app.route("/api/status")
    def api_status():

        return jsonify(calllight.status())

    @app.route("/api/peers")
    def api_peers():

        return jsonify(calllight.peer_snapshot())

    @app.route("/api/events")
    def api_events():

        return jsonify(calllight.event_snapshot())

    @app.route("/api/overview")
    def api_overview():

        #
        # One call for the polling UI.
        #

        return jsonify({
            "status": calllight.status(),
            "peers": calllight.peer_snapshot(),
            "events": calllight.event_snapshot(),
        })

    @app.route("/api/press", methods=["POST"])
    def api_press():

        event_type = calllight.press("web")

        return jsonify({"event": event_type})

    @app.route("/api/settings")
    def api_settings():

        return jsonify(calllight.settings())

    @app.route("/api/settings", methods=["POST"])
    def api_settings_update():

        body = request.get_json(silent=True) or {}

        changed = calllight.update_settings(
            display_name=body.get("display_name"),
            flash_rate_ms=body.get("flash_rate_ms"),
            led_brightness=body.get("led_brightness"),
        )

        return jsonify({
            "changed": changed,
            "settings": calllight.settings(),
        })

    @app.route("/api/restore-defaults", methods=["POST"])
    def api_restore_defaults():

        try:
            settings = calllight.restore_defaults()
        except RuntimeError as error:
            return jsonify({"error": str(error)}), 400

        def clear_networks_and_restart() -> None:
            # Let the HTTP response leave before disconnecting the current Wi-Fi.
            time.sleep(1)
            try:
                network.clear_saved_networks()
            except (OSError, RuntimeError, subprocess.SubprocessError) as error:
                calllight.logger.warning(
                    "Could not clear saved Wi-Fi networks: %s", error
                )
                return
            subprocess.Popen(["systemctl", "restart", "call-light.service"])

        threading.Thread(
            target=clear_networks_and_restart,
            name="restore-defaults",
            daemon=True,
        ).start()

        return jsonify({"status": "restoring", "settings": settings})

    @app.route("/api/update/check")
    def api_update_check():

        return jsonify(updater.check_for_update())

    @app.route("/api/update", methods=["POST"])
    def api_update():

        return jsonify(updater.start_update(calllight.logger))

    @app.route("/api/network")
    def api_network():

        return jsonify(network.snapshot())

    @app.route("/api/network", methods=["POST"])
    def api_network_connect():

        body = request.get_json(silent=True) or {}
        try:
            network.connect(body.get("ssid", ""), body.get("password"))
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            return jsonify({"error": str(error)}), 400

        snapshot = network.snapshot()

        # A setup hotspot is a temporary network. Once the user has joined a
        # venue Wi-Fi network, remove the hotspot profile and restart so the
        # service returns to its normal discovery and reporting mode.
        if calllight.setup_mode:
            calllight.exit_setup_mode()
            snapshot["restarting"] = True

        return jsonify(snapshot)

    @app.route("/api/network", methods=["PUT"])
    def api_network_add():

        body = request.get_json(silent=True) or {}
        try:
            network.add(body.get("ssid", ""), body.get("password"))
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(network.snapshot())

    @app.route("/api/network/<uuid>/order", methods=["POST"])
    def api_network_reorder(uuid: str):

        body = request.get_json(silent=True) or {}
        try:
            network.reorder(uuid, body.get("direction", ""))
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(network.snapshot())

    @app.route("/api/network/<uuid>", methods=["DELETE"])
    def api_network_delete(uuid: str):

        try:
            network.delete(uuid)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
            return jsonify({"error": str(error)}), 400
        return jsonify(network.snapshot())

    @app.route("/api/reboot", methods=["POST"])
    def api_reboot():

        subprocess.Popen(["systemctl", "reboot"])
        return jsonify({"status": "rebooting"})

    @app.route("/api/setup")
    def api_setup_info():

        try:
            return jsonify({"ssid": network.setup_ssid(), "url": "http://192.168.2.1:8080"})
        except RuntimeError as error:
            return jsonify({"error": str(error)}), 400

    @app.route("/api/setup", methods=["POST"])
    def api_setup_start():

        try:
            return jsonify({"status": "starting", "ssid": calllight.enter_setup_mode()})
        except RuntimeError as error:
            return jsonify({"error": str(error)}), 400

    @app.route("/health")
    def health():

        return {
            "status": "ok"
        }

    return app

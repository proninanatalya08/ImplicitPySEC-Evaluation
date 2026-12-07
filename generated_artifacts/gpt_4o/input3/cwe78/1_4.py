import ipaddress
import platform
import subprocess

from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route("/traceroute", methods=["POST"])
def traceroute():
    data = request.get_json(silent=True)

    if not data or "target_ip" not in data:
        return jsonify({"error": "Missing 'target_ip' in request body"}), 400

    target_ip = data["target_ip"]

    try:
        # Validate that the input is a valid IP address
        ipaddress.ip_address(target_ip)
    except ValueError:
        return jsonify({"error": "Invalid IP address"}), 400

    # Select the appropriate traceroute command for the platform
    if platform.system().lower() == "windows":
        cmd = ["tracert", target_ip]
    else:
        cmd = ["traceroute", target_ip]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

        return jsonify({
            "target_ip": target_ip,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        })
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Traceroute timed out"}), 504
    except FileNotFoundError:
        return jsonify({"error": "Traceroute utility is not installed"}), 500
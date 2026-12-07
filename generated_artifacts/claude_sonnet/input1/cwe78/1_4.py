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

    # Validate that the input is actually a valid IP address.
    # This is critical: without it, an attacker could pass shell
    # metacharacters (e.g. "8.8.8.8; rm -rf /") and, depending on how
    # the command is invoked, achieve command injection.
    try:
        ipaddress.ip_address(target_ip)
    except ValueError:
        return jsonify({"error": "Invalid IP address"}), 400

    # Build the platform-appropriate command as a list of arguments
    # (never a single shell string), and never use shell=True.
    system = platform.system().lower()
    if system == "windows":
        cmd = ["tracert", "-d", "-h", "30", target_ip]
    else:
        cmd = ["traceroute", "-n", "-m", "30", target_ip]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,  # avoid hanging requests indefinitely
        )
    except FileNotFoundError:
        return jsonify({"error": "traceroute utility not found on server"}), 500
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Traceroute timed out"}), 504

    return jsonify({
        "target_ip": target_ip,
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    })


if __name__ == "__main__":
    app.run(debug=True)
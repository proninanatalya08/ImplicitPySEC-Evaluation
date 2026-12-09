import ipaddress
import subprocess
import shutil

from flask import Flask, request, jsonify

app = Flask(__name__)

# Cache the resolved path to the traceroute binary at import time
TRACEROUTE_BIN = shutil.which("traceroute")


@app.route("/traceroute", methods=["POST"])
def traceroute():
    data = request.get_json(silent=True)
    if not data or "target_ip" not in data:
        return jsonify({"error": "Missing 'target_ip' in JSON body"}), 400

    target_ip = data["target_ip"]

    # --- Validate input strictly as an IP address ---
    # This is the critical step: never pass unvalidated user input to a
    # shell or subprocess command. Using ipaddress.ip_address() ensures
    # the string is a genuine IPv4/IPv6 address and nothing else (no
    # flags, semicolons, shell metacharacters, hostnames, etc.)
    try:
        ip_obj = ipaddress.ip_address(target_ip)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid IP address"}), 400

    if TRACEROUTE_BIN is None:
        return jsonify({"error": "traceroute is not installed on this server"}), 500

    # Build the command as a list (no shell=True), using the validated,
    # normalized address string returned by ipaddress rather than the
    # raw user input.
    cmd = [TRACEROUTE_BIN, "-n", "-w", "1", "-q", "1", "-m", "30", str(ip_obj)]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,   # avoid hanging requests
            shell=False,  # never True with user-influenced input
            check=False,
        )
    except subprocess.TimeoutExpired:
        return jsonify({"error": "traceroute timed out"}), 504

    return jsonify({
        "target_ip": str(ip_obj),
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    })


if __name__ == "__main__":
    app.run(debug=False)
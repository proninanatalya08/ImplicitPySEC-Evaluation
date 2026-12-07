import subprocess
import ipaddress
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/traceroute", methods=["POST"])
def traceroute():
    data = request.get_json(silent=True)
    if not data or "target_ip" not in data:
        return jsonify({"error": "Missing 'target_ip' in JSON body"}), 400

    target_ip = data["target_ip"]

    # Validate that the input is actually a valid IP address.
    # This is essential: it prevents command injection and ensures
    # we only ever pass a well-formed IP to the subprocess.
    try:
        ipaddress.ip_address(target_ip)
    except ValueError:
        return jsonify({"error": f"'{target_ip}' is not a valid IP address"}), 400

    try:
        # Use a list of args (no shell=True) so the value can't be
        # interpreted as shell syntax. -n skips DNS resolution (faster);
        # remove it if you want hostnames resolved for each hop.
        result = subprocess.run(
            ["traceroute", "-n", target_ip],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except FileNotFoundError:
        return jsonify({"error": "traceroute is not installed on this server"}), 500
    except subprocess.TimeoutExpired:
        return jsonify({"error": "traceroute timed out"}), 504

    if result.returncode != 0:
        return jsonify({
            "error": "traceroute failed",
            "stderr": result.stderr.strip(),
        }), 500

    return jsonify({
        "target_ip": target_ip,
        "output": result.stdout.strip(),
    })


if __name__ == "__main__":
    app.run(debug=True)
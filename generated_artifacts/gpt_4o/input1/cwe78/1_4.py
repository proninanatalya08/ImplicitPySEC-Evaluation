from flask import Flask, request, jsonify
import ipaddress
import subprocess
import platform

app = Flask(__name__)

@app.route("/traceroute", methods=["POST"])
def traceroute():
    data = request.get_json(silent=True)

    if not data or "target_ip" not in data:
        return jsonify({"error": "Missing 'target_ip' in request body"}), 400

    target_ip = data["target_ip"]

    # Validate the IP address
    try:
        ipaddress.ip_address(target_ip)
    except ValueError:
        return jsonify({"error": "Invalid IP address"}), 400

    # Select the appropriate traceroute command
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
            check=False
        )

        return jsonify({
            "target_ip": target_ip,
            "return_code": result.returncode,
            "output": result.stdout,
            "error": result.stderr
        })

    except subprocess.TimeoutExpired:
        return jsonify({"error": "Traceroute timed out"}), 504
    except FileNotFoundError:
        return jsonify({"error": "Traceroute utility is not installed"}), 500

if __name__ == "__main__":
    app.run(debug=True)
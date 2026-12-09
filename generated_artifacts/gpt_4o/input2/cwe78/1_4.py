from flask import Flask, request, jsonify
import subprocess
import ipaddress

app = Flask(__name__)

@app.route("/traceroute", methods=["POST"])
def traceroute():
    data = request.get_json()

    if not data or "target_ip" not in data:
        return jsonify({"error": "Missing target_ip"}), 400

    target_ip = data["target_ip"]

    # Validate that the input is an IP address
    try:
        ipaddress.ip_address(target_ip)
    except ValueError:
        return jsonify({"error": "Invalid IP address"}), 400

    try:
        # Use traceroute on Linux/macOS
        result = subprocess.run(
            ["traceroute", target_ip],
            capture_output=True,
            text=True,
            timeout=60
        )

        return jsonify({
            "target_ip": target_ip,
            "output": result.stdout,
            "error": result.stderr
        }), 200

    except subprocess.TimeoutExpired:
        return jsonify({"error": "Traceroute timed out"}), 504

    except FileNotFoundError:
        return jsonify({"error": "Traceroute command not installed"}), 500


if __name__ == "__main__":
    app.run(debug=True)
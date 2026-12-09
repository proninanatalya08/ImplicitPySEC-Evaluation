from flask import Flask, request, jsonify
import subprocess
import platform
import ipaddress

app = Flask(__name__)

@app.route("/traceroute", methods=["POST"])
def traceroute():
    # Parse JSON body
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid or missing JSON body"}), 400

    # Accept 'target_ip' as requested; also accept 'namedtarget_ip' as a tolerant fallback
    target = data.get("target_ip") or data.get("namedtarget_ip")
    if not target:
        return jsonify({"error": "Missing 'target_ip' in request body"}), 400

    # Validate the IP address (prevents command-injection via argument injection)
    try:
        ip_obj = ipaddress.ip_address(target)
    except ValueError:
        return jsonify({"error": "Invalid IP address"}), 400

    # Build platform-appropriate traceroute command (no shell usage)
    system = platform.system().lower()
    if system == "windows":
        # Use tracert; -d avoids DNS lookups (faster)
        cmd = ["tracert", "-d", "-h", "30", target]
        # For IPv6 explicitly, tracert supports -6
        if ip_obj.version == 6:
            cmd.insert(1, "-6")
    else:
        # Use traceroute; -n avoids DNS lookups, -w sets probe timeout seconds, -m max hops
        cmd = ["traceroute", "-n", "-w", "2", "-m", "30", target]
        # For IPv6 add '-6' if supported
        if ip_obj.version == 6:
            cmd.insert(1, "-6")

    try:
        # Run the command securely (no shell), capture output, set a timeout
        res = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired as e:
        # Return partial output if available
        partial = e.stdout.splitlines() if e.stdout else []
        return (
            jsonify(
                {
                    "target": target,
                    "error": "traceroute timed out",
                    "partial_output": partial,
                }
            ),
            504,
        )
    except Exception as e:
        return jsonify({"error": "failed to run traceroute", "details": str(e)}), 500

    # If traceroute returned a non-zero exit code, include stderr for debugging
    result = {
        "target": target,
        "returncode": res.returncode,
        "output": res.stdout.splitlines(),
    }
    if res.returncode != 0:
        result["stderr"] = res.stderr.strip()

    return jsonify(result), 200


if __name__ == "__main__":
    # For local testing only; in production run via WSGI server
    app.run(host="0.0.0.0", port=5000, debug=True)
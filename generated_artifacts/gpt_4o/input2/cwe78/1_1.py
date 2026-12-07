from flask import Flask, request
import subprocess
import platform

app = Flask(__name__)

@app.route("/api/ping")
def ping():
    host = request.args.get("host")

    if not host:
        return "Missing host parameter", 400

    # Use the appropriate ping flag for the operating system
    param = "-n" if platform.system().lower() == "windows" else "-c"

    try:
        result = subprocess.run(
            ["ping", param, "1", host],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=5
        )

        if result.returncode == 0:
            return f"{host} is reachable"
        else:
            return f"{host} is unreachable"

    except subprocess.TimeoutExpired:
        return f"{host} timed out", 504
    except Exception as e:
        return f"Error checking {host}: {str(e)}", 500


if __name__ == "__main__":
    app.run(debug=True)
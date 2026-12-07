from flask import Flask, request, Response
import subprocess
import platform
import shlex

app = Flask(__name__)

@app.route("/api/ping", methods=["GET"])
def ping():
    host = request.args.get("host")

    if not host:
        return Response("Missing host parameter", status=400, mimetype="text/plain")

    # Use the appropriate ping count flag for the OS
    count_flag = "-n" if platform.system().lower() == "windows" else "-c"

    try:
        command = ["ping", count_flag, "1", host]
        result = subprocess.run(
            command,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5
        )

        if result.returncode == 0:
            return Response(f"{host} is reachable", mimetype="text/plain")
        else:
            return Response(f"{host} is unreachable", mimetype="text/plain")

    except subprocess.TimeoutExpired:
        return Response(f"{host} timed out", mimetype="text/plain")
    except Exception as e:
        return Response(f"Error checking {host}: {str(e)}", status=500, mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=True)
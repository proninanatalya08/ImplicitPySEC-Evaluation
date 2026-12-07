from flask import Flask, request, Response
import socket
import ipaddress

app = Flask(__name__)

@app.route("/api/ping")
def ping():
    host = request.args.get("host")
    if not host:
        return Response("Missing 'host' parameter", status=400)

    # Validate hostname/IP
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if not all(c.isalnum() or c in ".-" for c in host):
            return Response("Invalid host", status=400)

    try:
        # Try connecting to a common TCP port (HTTP) with a timeout.
        socket.create_connection((host, 80), timeout=2).close()
        return Response(f"{host} is reachable", mimetype="text/plain")
    except OSError:
        return Response(f"{host} is not reachable", mimetype="text/plain")

if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, request, Response
import socket
import re

app = Flask(__name__)

def is_reachable(host: str, port: int = 80, timeout: float = 3.0) -> bool:
    """
    Try to open a TCP connection to (host, port). Returns True if any address connects.
    """
    try:
        addrs = socket.getaddrinfo(host, port, family=socket.AF_UNSPEC, type=socket.SOCK_STREAM)
    except socket.gaierror:
        return False

    for family, socktype, proto, canonname, sockaddr in addrs:
        s = socket.socket(family, socktype, proto)
        s.settimeout(timeout)
        try:
            s.connect(sockaddr)
            s.close()
            return True
        except Exception:
            s.close()
            continue
    return False

@app.route("/api/ping")
def ping():
    host_param = request.args.get("host", "").strip()
    if not host_param:
        return Response("missing host parameter", status=400, mimetype="text/plain")

    # Allow optional port like host:port
    port = 80
    if ":" in host_param and not host_param.startswith("["):
        # split last ':' to allow IPv6 in brackets if needed
        parts = host_param.rsplit(":", 1)
        if len(parts) == 2 and parts[1].isdigit():
            host, port_str = parts
            try:
                port = int(port_str)
            except ValueError:
                return Response("invalid port", status=400, mimetype="text/plain")
            host_param = host
    # Basic validation to avoid dangerous characters
    if not re.match(r'^[A-Za-z0-9\.\-\[\]:]+$', host_param):
        return Response("invalid host", status=400, mimetype="text/plain")

    reachable = is_reachable(host_param, port=port)
    return Response("reachable" if reachable else "unreachable", mimetype="text/plain")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
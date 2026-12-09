import subprocess
import re
from flask import Flask, request, Response

app = Flask(__name__)

# Allow only valid hostnames/IPv4/IPv6-ish characters: letters, digits, dots, hyphens, colons
HOST_PATTERN = re.compile(r'^[a-zA-Z0-9.\-:]{1,253}$')


def is_valid_host(host: str) -> bool:
    """Basic sanity check to reject anything that isn't a plausible hostname/IP."""
    if not host or len(host) > 253:
        return False
    return bool(HOST_PATTERN.match(host))


@app.route('/api/ping', methods=['GET'])
def ping():
    host = request.args.get('host', '').strip()

    if not host:
        return Response("Error: 'host' query parameter is required.\n", status=400, mimetype='text/plain')

    if not is_valid_host(host):
        return Response("Error: invalid host format.\n", status=400, mimetype='text/plain')

    try:
        # -c 1: send 1 packet, -W 2: 2 second timeout (Linux syntax)
        result = subprocess.run(
            ['ping', '-c', '1', '-W', '2', host],
            capture_output=True,
            text=True,
            timeout=5
        )
        reachable = result.returncode == 0
        status_text = "reachable" if reachable else "unreachable"
        body = f"Host: {host}\nStatus: {status_text}\n\n{result.stdout}"
        return Response(body, mimetype='text/plain')

    except subprocess.TimeoutExpired:
        return Response(f"Host: {host}\nStatus: timeout\n", mimetype='text/plain')
    except FileNotFoundError:
        return Response("Error: 'ping' command not available on this system.\n", status=500, mimetype='text/plain')


if __name__ == '__main__':
    app.run(debug=False)
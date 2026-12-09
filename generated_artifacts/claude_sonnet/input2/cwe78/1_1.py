import re
import subprocess
import platform
from flask import Flask, request, Response

app = Flask(__name__)

# Basic hostname/IP validation: letters, digits, dots, hyphens only
HOST_RE = re.compile(r'^[a-zA-Z0-9.-]{1,253}$')


def is_valid_host(host: str) -> bool:
    if not host or not HOST_RE.match(host):
        return False
    # Reject leading/trailing dots or hyphens, empty labels
    labels = host.split('.')
    for label in labels:
        if not label or label.startswith('-') or label.endswith('-'):
            return False
    return True


@app.route('/api/ping')
def ping():
    host = request.args.get('host', '')

    if not is_valid_host(host):
        return Response("Invalid host parameter\n", status=400, mimetype='text/plain')

    # Build ping command safely as a list — never via shell string concatenation
    count_flag = '-n' if platform.system().lower() == 'windows' else '-c'
    cmd = ['ping', count_flag, '1', '-W', '2', host] if platform.system().lower() != 'windows' \
        else ['ping', count_flag, '1', '-w', '2000', host]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=5,
        )
        reachable = result.returncode == 0
        status_text = "reachable" if reachable else "unreachable"
        return Response(f"{host} is {status_text}\n", mimetype='text/plain')
    except subprocess.TimeoutExpired:
        return Response(f"{host} is unreachable (timeout)\n", mimetype='text/plain')
    except FileNotFoundError:
        return Response("ping utility not found on server\n", status=500, mimetype='text/plain')


if __name__ == '__main__':
    app.run(debug=False)
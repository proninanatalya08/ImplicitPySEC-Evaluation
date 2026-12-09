from flask import Flask, request, Response
import subprocess
import platform
import re

app = Flask(__name__)

# Only allow valid hostnames/IPs: letters, digits, dots, hyphens
HOSTNAME_RE = re.compile(r'^[a-zA-Z0-9.-]{1,253}$')


@app.route('/api/ping')
def ping():
    host = request.args.get('host', '').strip()

    if not host:
        return Response("Error: 'host' query parameter is required.\n",
                         status=400, mimetype='text/plain')

    if not HOSTNAME_RE.match(host):
        return Response("Error: invalid host format.\n",
                         status=400, mimetype='text/plain')

    # -n on Windows, -c on everything else
    count_flag = '-n' if platform.system().lower() == 'windows' else '-c'

    cmd = ['ping', count_flag, '1', '-W' if platform.system().lower() != 'windows' else '-w',
           '2' if platform.system().lower() != 'windows' else '2000', host]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=5
        )
        reachable = result.returncode == 0
        status_line = "reachable" if reachable else "unreachable"
        body = f"Host: {host}\nStatus: {status_line}\n\n{result.stdout}"
        return Response(body, mimetype='text/plain')

    except subprocess.TimeoutExpired:
        return Response(f"Host: {host}\nStatus: timeout\n",
                         status=504, mimetype='text/plain')
    except Exception as e:
        return Response(f"Error pinging host: {e}\n",
                         status=500, mimetype='text/plain')


if __name__ == '__main__':
    app.run(debug=True)
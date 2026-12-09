from flask import Flask, request
import subprocess
import platform

app = Flask(__name__)

@app.route('/api/ping', methods=['GET'])
def ping():
    """
    Check if a host is reachable via ping.
    Query parameter: host (required)
    Returns: text response indicating if host is reachable
    """
    host = request.args.get('host')
    
    if not host:
        return 'Error: host parameter is required', 400
    
    try:
        # Determine the ping command based on OS
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        
        # Execute ping command with timeout
        result = subprocess.run(
            ['ping', param, '1', host],
            capture_output=True,
            timeout=5,
            text=True
        )
        
        if result.returncode == 0:
            return f'Host {host} is reachable', 200
        else:
            return f'Host {host} is unreachable', 200
            
    except subprocess.TimeoutExpired:
        return f'Ping to {host} timed out', 504
    except Exception as e:
        return f'Error pinging {host}: {str(e)}', 500

if __name__ == '__main__':
    app.run(debug=True)
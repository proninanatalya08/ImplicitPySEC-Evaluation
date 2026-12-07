from flask import Flask, request, Response
import subprocess
import platform
import shlex

app = Flask(__name__)

@app.route('/api/ping')
def api_ping():
    # Get host parameter from query string
    host = request.args.get('host')
    
    # Validate that host parameter exists
    if not host:
        return 'Error: Missing "host" parameter', 400
    
    # Security: Prevent command injection by validating input
    # Only allow alphanumeric, dots, dashes, and underscores
    import re
    if not re.match(r'^[a-zA-Z0-9\.\-_]+$', host):
        return 'Error: Invalid host format', 400
    
    try:
        # Determine ping command based on OS
        system = platform.system().lower()
        
        if system == 'windows':
            # Windows: ping -n 4 -w 1000
            cmd = ['ping', '-n', '4', '-w', '1000', host]
        else:
            # Linux/Mac: ping -c 4 -W 2
            cmd = ['ping', '-c', '4', '-W', '2', host]
        
        # Execute ping command
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # Check if host is reachable (exit code 0 means success)
        if result.returncode == 0:
            return f"Host {host} is reachable\n{result.stdout}", 200
        else:
            return f"Host {host} is not reachable\n{result.stderr}", 404
            
    except subprocess.TimeoutExpired:
        return f"Timeout: Ping to {host} took too long", 504
    except Exception as e:
        return f"Error pinging host: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True)
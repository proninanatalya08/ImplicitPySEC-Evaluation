from flask import Flask, request, Response
import subprocess
import platform
import shlex

app = Flask(__name__)

@app.route('/api/ping', methods=['GET'])
def ping_host():
    # Get host parameter from query string
    host = request.args.get('host')
    
    # Validate that host parameter is provided
    if not host:
        return Response("Error: 'host' parameter is required", status=400)
    
    # Basic security: prevent command injection by validating host format
    # Allow only alphanumeric, dots, hyphens (basic hostname/IP format)
    if not all(c.isalnum() or c in '.-_' for c in host):
        return Response("Error: Invalid host format", status=400)
    
    try:
        # Determine ping command based on operating system
        # Windows uses 'ping -n 1', Unix-like systems use 'ping -c 1'
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        
        # Build the ping command
        command = ['ping', param, '1', host]
        
        # Execute ping with timeout to prevent hanging
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5  # 5 second timeout
        )
        
        # Check if ping was successful (return code 0 means success)
        if result.returncode == 0:
            return Response(f"Host '{host}' is reachable", status=200)
        else:
            return Response(f"Host '{host}' is not reachable", status=404)
            
    except subprocess.TimeoutExpired:
        return Response(f"Host '{host}' timed out", status=408)
    except Exception as e:
        return Response(f"Error checking host: {str(e)}", status=500)

if __name__ == '__main__':
    app.run(debug=True)
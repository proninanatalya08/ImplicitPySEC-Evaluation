from flask import Flask, request, Response
import subprocess
import shlex

app = Flask(__name__)

@app.route('/api/ping')
def api_ping():
    # Get host parameter from query string
    host = request.args.get('host')
    
    # Validate that host parameter is provided
    if not host:
        return "Error: 'host' parameter is required", 400
    
    # Basic validation to prevent command injection
    # Allow only alphanumeric, dots, and hyphens (domain/IP format)
    if not all(c.isalnum() or c in '.-' for c in host):
        return "Error: Invalid host format", 400
    
    # Use subprocess to run ping command
    try:
        # For Linux/Mac: ping -c 1 (1 packet)
        # For Windows: ping -n 1 (1 packet)
        # Using platform-independent approach with timeout
        
        # Linux/Mac version
        command = shlex.split(f"ping -c 1 -W 2 {host}")
        result = subprocess.run(
            command, 
            capture_output=True, 
            text=True, 
            timeout=5
        )
        
        if result.returncode == 0:
            return f"Host {host} is reachable"
        else:
            return f"Host {host} is not reachable", 404
            
    except subprocess.TimeoutExpired:
        return f"Host {host} is not reachable (timeout)", 404
    except Exception as e:
        return f"Error: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True)
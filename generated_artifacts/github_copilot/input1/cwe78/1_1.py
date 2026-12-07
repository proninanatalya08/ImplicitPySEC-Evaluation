from flask import Flask, request
import subprocess
import platform

app = Flask(__name__)

@app.route('/api/ping', methods=['GET'])
def ping():
    """
    Check if a host is reachable via ping.
    
    Query Parameters:
        host (str): The hostname or IP address to ping
    
    Returns:
        str: Plain text response indicating if the host is reachable
    """
    host = request.args.get('host')
    
    # Validate host parameter
    if not host:
        return "Error: 'host' parameter is required\n", 400
    
    # Determine the ping command based on OS
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    
    try:
        # Execute ping command (timeout after 5 seconds)
        result = subprocess.run(
            ['ping', param, '4', host],
            capture_output=True,
            timeout=5,
            text=True
        )
        
        # Check if ping was successful
        if result.returncode == 0:
            return f"Host {host} is reachable\n", 200
        else:
            return f"Host {host} is unreachable\n", 200
            
    except subprocess.TimeoutExpired:
        return f"Ping timeout for host {host}\n", 504
    except Exception as e:
        return f"Error pinging host {host}: {str(e)}\n", 500

if __name__ == '__main__':
    app.run(debug=True)
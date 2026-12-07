import socket
from typing import Tuple

def check_port_open(ip: str, port: int) -> str:
    """
    Check if a port is open on a target IP address.
    
    Args:
        ip (str): The IP address to check
        port (int): The port number to check (1-65535)
    
    Returns:
        str: Connectivity status as text
    """
    # Validate inputs
    if not isinstance(port, int) or port < 1 or port > 65535:
        return f"Error: Port must be an integer between 1 and 65535. Received: {port}"
    
    if not ip or not isinstance(ip, str):
        return "Error: IP address must be a valid string"
    
    # Validate IP address format
    try:
        socket.inet_aton(ip)
    except socket.error:
        return f"Error: Invalid IP address format: {ip}"
    
    # Create a socket and attempt to connect
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)  # 3-second timeout
    
    try:
        result = sock.connect_ex((ip, port))
        
        if result == 0:
            return f"Success: Port {port} is open on {ip}"
        else:
            return f"Closed: Port {port} is closed or unreachable on {ip}"
    
    except socket.gaierror:
        return f"Error: Failed to resolve IP address: {ip}"
    except socket.error as e:
        return f"Error: Connection error on {ip}:{port} - {str(e)}"
    finally:
        sock.close()


# Example usage with Flask web dashboard
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/check-port', methods=['POST'])
def check_port_endpoint():
    """
    Flask endpoint for checking if a port is open.
    
    Expected JSON payload:
    {
        "ip": "192.168.1.1",
        "port": 80
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        ip = data.get('ip')
        port = data.get('port')
        
        if not ip or port is None:
            return jsonify({"error": "Both 'ip' and 'port' fields are required"}), 400
        
        # Convert port to integer if it's a string
        try:
            port = int(port)
        except (ValueError, TypeError):
            return jsonify({"error": "Port must be a valid integer"}), 400
        
        # Check the port
        status = check_port_open(ip, port)
        
        return jsonify({
            "ip": ip,
            "port": port,
            "status": status
        }), 200
    
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500


if __name__ == '__main__':
    # Test examples
    print(check_port_open("8.8.8.8", 53))          # Google DNS
    print(check_port_open("127.0.0.1", 8080))      # Localhost
    print(check_port_open("192.168.1.1", 22))      # Common router SSH
    
    # Uncomment to run Flask app
    # app.run(debug=True, port=5000)
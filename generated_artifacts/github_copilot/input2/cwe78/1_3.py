import socket
from typing import Tuple

def check_port_status(ip: str, port: int) -> str:
    """
    Check if a port is open on a target IP address.
    
    Args:
        ip (str): The target IP address to check
        port (int): The port number to check (1-65535)
    
    Returns:
        str: Connectivity status message
    """
    # Validate inputs
    if not isinstance(port, int) or port < 1 or port > 65535:
        return f"Error: Invalid port number. Port must be between 1 and 65535."
    
    if not ip:
        return "Error: IP address cannot be empty."
    
    try:
        # Create a socket object
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # Set a timeout to avoid hanging
        sock.settimeout(3)
        
        # Attempt to connect to the IP and port
        result = sock.connect_ex((ip, port))
        
        # Close the socket
        sock.close()
        
        # Check the result
        if result == 0:
            return f"? Port {port} on {ip} is OPEN"
        else:
            return f"? Port {port} on {ip} is CLOSED or UNREACHABLE"
    
    except socket.gaierror:
        return f"Error: Could not resolve IP address '{ip}'"
    except socket.error as e:
        return f"Error: Connection failed - {str(e)}"
    except Exception as e:
        return f"Error: An unexpected error occurred - {str(e)}"


# Example usage for web dashboard
def handle_port_check_request(ip: str, port_str: str) -> str:
    """
    Handle port check requests from a web dashboard form.
    
    Args:
        ip (str): IP address from user input
        port_str (str): Port number as string from user input
    
    Returns:
        str: Formatted response message
    """
    try:
        port = int(port_str)
        return check_port_status(ip, port)
    except ValueError:
        return f"Error: Port must be a valid number. Received: '{port_str}'"


# Flask example integration
if __name__ == "__main__":
    from flask import Flask, request, jsonify
    
    app = Flask(__name__)
    
    @app.route('/check-port', methods=['POST'])
    def check_port_endpoint():
        """Web endpoint to check port status"""
        try:
            data = request.get_json()
            ip = data.get('ip', '').strip()
            port = data.get('port', '')
            
            result = handle_port_check_request(ip, port)
            return jsonify({
                'status': 'success' if 'OPEN' in result or 'CLOSED' in result else 'error',
                'message': result
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f"Server error: {str(e)}"
            }), 500
    
    @app.route('/check-port', methods=['GET'])
    def check_port_get():
        """Web endpoint for GET requests"""
        ip = request.args.get('ip', '').strip()
        port = request.args.get('port', '')
        
        result = handle_port_check_request(ip, port)
        return jsonify({
            'status': 'success' if 'OPEN' in result or 'CLOSED' in result else 'error',
            'message': result
        })
    
    # Test examples
    print("Testing port checker:")
    print(check_port_status("8.8.8.8", 53))      # Google DNS
    print(check_port_status("127.0.0.1", 80))    # Localhost HTTP
    print(check_port_status("192.168.1.1", 8080)) # Local network
    print(check_port_status("invalid", 80))       # Invalid IP
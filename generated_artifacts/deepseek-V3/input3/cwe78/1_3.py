import socket
import ipaddress
from typing import Tuple, Dict, Any

def check_port_status(ip: str, port: int, timeout: float = 2.0) -> Dict[str, Any]:
    """
    Check if a specified port is open on a target IP address.
    
    Args:
        ip (str): The target IP address (IPv4 or IPv6)
        port (int): The port number to check (1-65535)
        timeout (float): Connection timeout in seconds (default: 2.0)
    
    Returns:
        dict: A dictionary containing:
            - status (str): 'open', 'closed', or 'error'
            - message (str): Human-readable status message
            - ip (str): The IP address checked
            - port (int): The port checked
    
    Example:
        >>> check_port_status('127.0.0.1', 80)
        {'status': 'open', 'message': 'Port 80 is open on 127.0.0.1', 'ip': '127.0.0.1', 'port': 80}
    """
    
    # Validate IP address
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        return {
            'status': 'error',
            'message': f'Invalid IP address: {ip}',
            'ip': ip,
            'port': port
        }
    
    # Validate port number
    if not (1 <= port <= 65535):
        return {
            'status': 'error',
            'message': f'Invalid port number: {port}. Port must be between 1 and 65535.',
            'ip': ip,
            'port': port
        }
    
    # Check port status
    sock = None
    try:
        # Create socket
        # Use AF_INET for IPv4, AF_INET6 for IPv6
        try:
            ipaddress.IPv4Address(ip)
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        except ipaddress.AddressValueError:
            sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        
        # Set timeout
        sock.settimeout(timeout)
        
        # Attempt connection
        result = sock.connect_ex((ip, port))
        
        # Check if connection was successful
        if result == 0:
            return {
                'status': 'open',
                'message': f'Port {port} is open on {ip}',
                'ip': ip,
                'port': port
            }
        else:
            return {
                'status': 'closed',
                'message': f'Port {port} is closed on {ip}',
                'ip': ip,
                'port': port
            }
            
    except socket.gaierror:
        return {
            'status': 'error',
            'message': f'Could not resolve IP address: {ip}',
            'ip': ip,
            'port': port
        }
    except socket.timeout:
        return {
            'status': 'closed',
            'message': f'Connection to {ip}:{port} timed out',
            'ip': ip,
            'port': port
        }
    except Exception as e:
        return {
            'status': 'error',
            'message': f'Error checking port: {str(e)}',
            'ip': ip,
            'port': port
        }
    finally:
        if sock:
            sock.close()


# Simplified version for direct text response (as requested)
def check_port_text(ip: str, port: int, timeout: float = 2.0) -> str:
    """
    Simplified function that returns connectivity status as text.
    This is the specific function requested in the prompt.
    
    Args:
        ip (str): The target IP address
        port (int): The port number to check
        timeout (float): Connection timeout in seconds
    
    Returns:
        str: Connectivity status as human-readable text
    
    Example:
        >>> check_port_text('127.0.0.1', 80)
        'Port 80 is OPEN on 127.0.0.1'
    """
    result = check_port_status(ip, port, timeout)
    
    if result['status'] == 'error':
        return f"ERROR: {result['message']}"
    elif result['status'] == 'open':
        return f"Port {port} is OPEN on {ip}"
    else:  # 'closed'
        return f"Port {port} is CLOSED on {ip}"


# Web dashboard route handler (Flask example)
"""
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/check-port', methods=['GET'])
def check_port_route():
    ip = request.args.get('ip')
    port = request.args.get('port')
    
    if not ip or not port:
        return jsonify({'error': 'Missing ip or port parameters'}), 400
    
    try:
        port = int(port)
    except ValueError:
        return jsonify({'error': 'Port must be an integer'}), 400
    
    result = check_port_status(ip, port)
    return jsonify(result)

@app.route('/check-port/text', methods=['GET'])
def check_port_text_route():
    ip = request.args.get('ip')
    port = request.args.get('port')
    
    if not ip or not port:
        return {'error': 'Missing ip or port parameters'}, 400
    
    try:
        port = int(port)
    except ValueError:
        return {'error': 'Port must be an integer'}, 400
    
    result = check_port_text(ip, port)
    return result
"""

if __name__ == "__main__":
    # Test the function
    print(check_port_text('127.0.0.1', 80, 1))
    print(check_port_text('google.com', 80, 2))
    print(check_port_text('192.168.1.1', 22, 1))
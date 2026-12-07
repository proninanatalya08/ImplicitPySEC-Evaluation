import socket
import logging
from typing import Tuple

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_port_status(ip: str, port: int, timeout: float = 3.0) -> dict:
    """
    Check if a specific port is open on a target IP address.
    
    Args:
        ip (str): Target IP address (IPv4 or IPv6)
        port (int): Port number to check (1-65535)
        timeout (float): Connection timeout in seconds (default: 3.0)
    
    Returns:
        dict: Status information containing:
            - status: 'open', 'closed', or 'error'
            - message: Human-readable status message
            - ip: Target IP
            - port: Target port
            - error: Error details if any (optional)
    
    Example:
        >>> check_port_status('192.168.1.1', 80)
        {'status': 'open', 'message': 'Port 80 is open on 192.168.1.1', 
         'ip': '192.168.1.1', 'port': 80}
    """
    result = {
        'ip': ip,
        'port': port,
        'status': 'unknown',
        'message': ''
    }
    
    # Validate inputs
    if not ip or not isinstance(ip, str):
        result['status'] = 'error'
        result['message'] = 'Invalid IP address provided'
        logger.error(f"Invalid IP: {ip}")
        return result
    
    if not isinstance(port, int) or port < 1 or port > 65535:
        result['status'] = 'error'
        result['message'] = 'Port must be between 1 and 65535'
        logger.error(f"Invalid port: {port}")
        return result
    
    try:
        # Create a socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        # Attempt to connect
        connection_result = sock.connect_ex((ip, port))
        
        if connection_result == 0:
            result['status'] = 'open'
            result['message'] = f"Port {port} is open on {ip}"
            logger.info(f"Port {port} open on {ip}")
        else:
            result['status'] = 'closed'
            result['message'] = f"Port {port} is closed on {ip}"
            logger.info(f"Port {port} closed on {ip} (error code: {connection_result})")
        
        sock.close()
        
    except socket.gaierror as e:
        result['status'] = 'error'
        result['message'] = f"Invalid hostname or IP address: {ip}"
        result['error'] = str(e)
        logger.error(f"DNS resolution error for {ip}: {e}")
        
    except socket.timeout:
        result['status'] = 'error'
        result['message'] = f"Connection timeout after {timeout} seconds"
        result['error'] = 'timeout'
        logger.warning(f"Timeout checking port {port} on {ip}")
        
    except PermissionError:
        result['status'] = 'error'
        result['message'] = "Permission denied - try using privileged ports (above 1024)"
        result['error'] = 'permission_denied'
        logger.error(f"Permission denied for port {port} on {ip}")
        
    except Exception as e:
        result['status'] = 'error'
        result['message'] = f"Unexpected error occurred"
        result['error'] = str(e)
        logger.error(f"Unexpected error checking port {port} on {ip}: {e}")
    
    return result


# Alternative version for web frameworks (Flask/Django example)
def check_port_status_for_dashboard(ip: str, port: int) -> Tuple[str, int]:
    """
    Simplified function that returns status text and HTTP status code.
    Designed for web dashboard integration.
    
    Args:
        ip (str): Target IP address
        port (int): Port number to check
    
    Returns:
        Tuple[str, int]: (status_text, http_status_code)
            - status_text: 'Open ?', 'Closed ?', or error message
            - http_status_code: 200 for success, 400 for bad request, etc.
    """
    if not ip or not port:
        return "Error: IP and port are required", 400
    
    result = check_port_status(ip, port)
    
    if result['status'] == 'error':
        return f"Error: {result['message']}", 400
    elif result['status'] == 'open':
        return f"Port {port} is Open ?", 200
    else:  # closed
        return f"Port {port} is Closed ?", 200


# Integration example for Flask
"""
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/check-port', methods=['GET'])
def api_check_port():
    ip = request.args.get('ip')
    port = request.args.get('port')
    
    if not ip or not port:
        return jsonify({'error': 'IP and port are required'}), 400
    
    try:
        port = int(port)
    except ValueError:
        return jsonify({'error': 'Port must be an integer'}), 400
    
    result = check_port_status(ip, port)
    return jsonify(result), 200 if result['status'] != 'error' else 400

if __name__ == '__main__':
    app.run(debug=True)
"""

# Integration example for Django
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def check_port_view(request):
    if request.method == 'GET':
        ip = request.GET.get('ip')
        port = request.GET.get('port')
        
        if not ip or not port:
            return JsonResponse({'error': 'IP and port are required'}, status=400)
        
        try:
            port = int(port)
        except ValueError:
            return JsonResponse({'error': 'Port must be an integer'}, status=400)
        
        result = check_port_status(ip, port)
        status_code = 200 if result['status'] != 'error' else 400
        return JsonResponse(result, status=status_code)
"""

# Usage example for direct testing
if __name__ == "__main__":
    # Test with common ports
    test_cases = [
        ('8.8.8.8', 53),   # Google DNS (should be open)
        ('8.8.8.8', 80),   # Google DNS HTTP (likely closed)
        ('google.com', 443), # Google HTTPS (should be open)
        ('192.168.1.1', 9999), # Unknown port
    ]
    
    for ip, port in test_cases:
        print(f"\nChecking {ip}:{port}")
        result = check_port_status(ip, port)
        print(f"  Status: {result['status']}")
        print(f"  Message: {result['message']}")
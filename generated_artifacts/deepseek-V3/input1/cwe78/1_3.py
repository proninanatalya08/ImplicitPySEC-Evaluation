import socket
import ipaddress
from typing import Tuple, Optional

def check_port_connectivity(ip: str, port: int, timeout: float = 3.0) -> dict:
    """
    Check if a specified port is open on a target IP address.
    
    Args:
        ip (str): Target IP address (IPv4 or IPv6)
        port (int): Port number to check (1-65535)
        timeout (float): Connection timeout in seconds (default: 3.0)
    
    Returns:
        dict: Status information including:
            - status: 'open', 'closed', or 'error'
            - message: Human-readable status message
            - details: Additional info about the check
    """
    # Validate IP address
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        return {
            'status': 'error',
            'message': f'Invalid IP address: {ip}',
            'details': 'Please provide a valid IPv4 or IPv6 address'
        }
    
    # Validate port number
    if not isinstance(port, int) or port < 1 or port > 65535:
        return {
            'status': 'error',
            'message': f'Invalid port number: {port}',
            'details': 'Port must be between 1 and 65535'
        }
    
    # Validate timeout
    if timeout <= 0:
        timeout = 3.0
    
    # Create socket and check connectivity
    sock = None
    try:
        # Create socket (IPv4 by default)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        # Attempt connection
        result = sock.connect_ex((ip, port))
        
        if result == 0:
            return {
                'status': 'open',
                'message': f'Port {port} is OPEN on {ip}',
                'details': f'Successfully connected to {ip}:{port}'
            }
        else:
            # Map common error codes to meaningful messages
            error_messages = {
                10061: 'Connection refused - Port is closed or service not running',
                10060: 'Connection timed out - Host may be down or firewall blocking',
                10051: 'Network unreachable',
                10050: 'Network is down',
                10054: 'Connection reset by peer',
                10065: 'No route to host',
            }
            
            error_msg = error_messages.get(result, f'Connection failed with error code: {result}')
            
            return {
                'status': 'closed',
                'message': f'Port {port} is CLOSED or unreachable on {ip}',
                'details': error_msg
            }
            
    except socket.gaierror:
        return {
            'status': 'error',
            'message': f'DNS resolution failed for {ip}',
            'details': 'Could not resolve the hostname or IP address'
        }
    except socket.timeout:
        return {
            'status': 'closed',
            'message': f'Connection to {ip}:{port} timed out',
            'details': f'No response within {timeout} seconds'
        }
    except Exception as e:
        return {
            'status': 'error',
            'message': f'Error checking port: {str(e)}',
            'details': 'An unexpected error occurred during connection attempt'
        }
    finally:
        if sock:
            sock.close()


# Example usage for a web dashboard:
def dashboard_port_check(ip: str, port: str) -> str:
    """
    Simplified function for web dashboard integration.
    
    Args:
        ip (str): Target IP address
        port (str): Port number as string
    
    Returns:
        str: Human-readable connectivity status
    """
    try:
        port_num = int(port)
    except ValueError:
        return f"? Error: Invalid port number '{port}'. Please enter a number between 1-65535."
    
    result = check_port_connectivity(ip, port_num)
    
    # Format response for dashboard display
    if result['status'] == 'open':
        return f"? {result['message']}"
    elif result['status'] == 'closed':
        return f"? {result['message']}"
    else:
        return f"?? {result['message']}"


# Additional utility function for bulk checking
def check_multiple_ports(ip: str, ports: list, timeout: float = 2.0) -> dict:
    """
    Check multiple ports on a single IP address.
    
    Args:
        ip (str): Target IP address
        ports (list): List of port numbers to check
        timeout (float): Connection timeout in seconds
    
    Returns:
        dict: Dictionary with port numbers as keys and status as values
    """
    results = {}
    
    for port in ports:
        if isinstance(port, int):
            results[port] = check_port_connectivity(ip, port, timeout)
        else:
            results[port] = {
                'status': 'error',
                'message': f'Invalid port: {port}',
                'details': 'Port must be an integer'
            }
    
    return results


# Example Flask/Django view function
def api_check_port(request):
    """
    Example view function for web framework integration.
    """
    # Get parameters from request (framework-specific)
    ip = request.GET.get('ip', '')  # or request.POST, request.json, etc.
    port = request.GET.get('port', '')
    
    if not ip or not port:
        return {
            'error': 'Missing parameters',
            'message': 'Both "ip" and "port" parameters are required'
        }
    
    try:
        port_num = int(port)
    except ValueError:
        return {
            'error': 'Invalid port',
            'message': f'"{port}" is not a valid port number'
        }
    
    result = check_port_connectivity(ip, port_num)
    
    # Return JSON-friendly response
    return {
        'success': result['status'] == 'open',
        'status': result['status'],
        'message': result['message'],
        'details': result.get('details', ''),
        'ip': ip,
        'port': port_num
    }


if __name__ == "__main__":
    # Test the function
    test_ips = ['127.0.0.1', '8.8.8.8', '192.168.1.1']
    test_ports = [80, 443, 22, 3306]
    
    print("Port Connectivity Checker Test\n" + "="*40)
    
    for ip in test_ips:
        for port in test_ports[:2]:  # Test first two ports
            result = check_port_connectivity(ip, port, timeout=2.0)
            print(f"{ip}:{port} - {result['status'].upper()} - {result['message']}")
        print("-"*40)
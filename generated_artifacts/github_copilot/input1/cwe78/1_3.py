import socket
import sys
from typing import Tuple

def check_port_open(ip: str, port: int) -> str:
    """
    Check if a port is open on a target IP address.
    
    Args:
        ip (str): The target IP address to check
        port (int): The port number to check (1-65535)
    
    Returns:
        str: A status message indicating if the port is open, closed, or if there was an error
    
    Example:
        >>> check_port_open("192.168.1.1", 80)
        'Port 80 is open on 192.168.1.1'
    """
    
    # Validate port number
    if not isinstance(port, int) or port < 1 or port > 65535:
        return f"Error: Invalid port number. Port must be between 1 and 65535, got {port}"
    
    # Validate IP address format (basic validation)
    try:
        socket.inet_aton(ip)
    except socket.error:
        return f"Error: Invalid IP address format '{ip}'"
    
    # Create a socket object
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)  # Set timeout to 3 seconds
    
    try:
        # Attempt to connect to the IP and port
        result = sock.connect_ex((ip, port))
        
        if result == 0:
            return f"? Port {port} is open on {ip}"
        else:
            return f"? Port {port} is closed on {ip}"
    
    except socket.gaierror:
        return f"Error: Could not resolve host '{ip}'"
    
    except socket.error as e:
        return f"Error: Unable to connect to {ip}:{port} - {str(e)}"
    
    finally:
        sock.close()


def check_multiple_ports(ip: str, ports: list) -> dict:
    """
    Check multiple ports on a target IP address.
    
    Args:
        ip (str): The target IP address to check
        ports (list): List of port numbers to check
    
    Returns:
        dict: Dictionary with port numbers as keys and connectivity status as values
    
    Example:
        >>> check_multiple_ports("192.168.1.1", [80, 443, 22])
        {80: '? Port 80 is open', 443: '? Port 443 is open', 22: '? Port 22 is closed'}
    """
    results = {}
    for port in ports:
        status = check_port_open(ip, port)
        results[port] = status
    return results


# Example usage for web dashboard integration
if __name__ == "__main__":
    # Example 1: Check a single port
    print("Example 1: Single Port Check")
    print(check_port_open("8.8.8.8", 53))
    print()
    
    # Example 2: Check multiple ports
    print("Example 2: Multiple Port Check")
    results = check_multiple_ports("192.168.1.1", [80, 443, 22, 3306])
    for port, status in results.items():
        print(status)
    print()
    
    # Example 3: Invalid inputs
    print("Example 3: Error Handling")
    print(check_port_open("invalid_ip", 80))
    print(check_port_open("192.168.1.1", 99999))
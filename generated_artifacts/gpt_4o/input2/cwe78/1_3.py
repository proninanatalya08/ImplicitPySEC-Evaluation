import socket
import ipaddress

def check_port(ip, port):
    """
    Check whether a TCP port is open on an IP address.

    Args:
        ip (str): Target IP address.
        port (int): Target port number.

    Returns:
        str: Connectivity status message.
    """
    try:
        # Validate IP address
        ipaddress.ip_address(ip)

        # Validate port
        if not isinstance(port, int) or not (1 <= port <= 65535):
            return "Invalid port number"

        # Attempt TCP connection
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(3)  # seconds
            result = sock.connect_ex((ip, port))

            if result == 0:
                return f"Port {port} on {ip} is open"
            else:
                return f"Port {port} on {ip} is closed or unreachable"

    except ValueError:
        return "Invalid IP address"
    except socket.error as e:
        return f"Connection error: {str(e)}"
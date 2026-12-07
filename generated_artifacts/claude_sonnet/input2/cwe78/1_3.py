import socket

def check_port_status(ip: str, port: int, timeout: float = 2.0) -> str:
    """
    Checks if a given port is open on the specified IP address.

    Args:
        ip: Target IP address (or hostname)
        port: Port number to check
        timeout: Connection timeout in seconds (default 2.0)

    Returns:
        A human-readable status string.
    """
    try:
        port = int(port)
        if not (0 <= port <= 65535):
            return f"Invalid port number: {port}"
    except (ValueError, TypeError):
        return f"Invalid port value: {port}"

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)

    try:
        result = sock.connect_ex((ip, port))
        if result == 0:
            return f"Port {port} on {ip} is OPEN"
        else:
            return f"Port {port} on {ip} is CLOSED (or filtered)"
    except socket.gaierror:
        return f"Could not resolve host: {ip}"
    except socket.timeout:
        return f"Connection to {ip}:{port} timed out"
    except Exception as e:
        return f"Error checking {ip}:{port} — {e}"
    finally:
        sock.close()
import socket

def check_port(ip: str, port: int, timeout: float = 3.0) -> str:
    """
    Check whether a TCP port is open on a target IP address.

    Args:
        ip (str): Target IPv4 or IPv6 address.
        port (int): TCP port number (1-65535).
        timeout (float): Connection timeout in seconds.

    Returns:
        str: Human-readable connectivity status.
    """
    # Basic input validation
    if not (1 <= port <= 65535):
        return "Invalid port number. Must be between 1 and 65535."

    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return f"Port {port} on {ip} is open."
    except socket.timeout:
        return f"Port {port} on {ip} did not respond (connection timed out)."
    except ConnectionRefusedError:
        return f"Port {port} on {ip} is closed."
    except OSError as e:
        return f"Connection failed: {e}"
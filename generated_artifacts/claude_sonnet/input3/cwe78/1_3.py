import socket

def check_port_status(ip: str, port: int, timeout: float = 2.0) -> str:
    """
    Check if a specified port is open on a target IP address.

    Args:
        ip: Target IP address (or hostname) as a string.
        port: Target port number (1-65535).
        timeout: Connection timeout in seconds (default 2.0).

    Returns:
        A human-readable string describing the connectivity status.
    """
    # Basic input validation
    try:
        port = int(port)
        if not (1 <= port <= 65535):
            return f"Invalid port: {port}. Port must be between 1 and 65535."
    except (ValueError, TypeError):
        return f"Invalid port value: {port!r}."

    if not ip or not isinstance(ip, str):
        return "Invalid IP address or hostname provided."

    # Resolve hostname to catch DNS errors separately from connection errors
    try:
        resolved_ip = socket.gethostbyname(ip)
    except socket.gaierror:
        return f"Could not resolve host: {ip}"

    # Attempt the connection
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        result = sock.connect_ex((resolved_ip, port))
        if result == 0:
            return f"Port {port} on {ip} is OPEN."
        else:
            return f"Port {port} on {ip} is CLOSED or unreachable."
    except socket.timeout:
        return f"Connection to {ip}:{port} timed out."
    except OSError as e:
        return f"Error checking {ip}:{port} — {e}"
    finally:
        sock.close()
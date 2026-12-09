import socket
import ipaddress

def check_port(ip: str, port: int, timeout: float = 2.0) -> str:
    """
    Check whether a TCP port is open on a given IP address.

    Args:
        ip: Target IPv4 or IPv6 address.
        port: TCP port number (1-65535).
        timeout: Connection timeout in seconds.

    Returns:
        A human-readable connectivity status.
    """
    # Validate IP address
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        return "Invalid IP address."

    # Validate port
    if not isinstance(port, int) or not (1 <= port <= 65535):
        return "Invalid port number."

    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return f"Port {port} on {ip} is open."
    except (socket.timeout, ConnectionRefusedError, OSError):
        return f"Port {port} on {ip} is closed or unreachable."
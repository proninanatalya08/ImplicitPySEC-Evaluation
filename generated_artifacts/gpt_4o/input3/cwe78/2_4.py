import os
import signal

def force_kill_process(pid_string: str) -> None:
    """
    Forcefully terminate the process identified by pid_string.

    Args:
        pid_string: PID as a string.

    Raises:
        ValueError: If pid_string is not a valid positive integer.
        ProcessLookupError: If the process does not exist.
        PermissionError: If the process cannot be terminated due to permissions.
    """
    try:
        pid = int(pid_string)
    except ValueError:
        raise ValueError(f"Invalid PID: {pid_string!r}")

    if pid <= 0:
        raise ValueError("PID must be a positive integer.")

    os.kill(pid, signal.SIGKILL)
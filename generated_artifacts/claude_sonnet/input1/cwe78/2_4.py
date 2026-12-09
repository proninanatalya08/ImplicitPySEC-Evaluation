import os
import signal
import sys

def force_kill_process(pidstring):
    """
    Forcefully terminate a process given its PID as a string.

    Args:
        pidstring: The process ID, as a string (e.g. from sys.argv or user input).

    Returns:
        True if the kill signal was sent successfully.

    Raises:
        ValueError: if pidstring is not a valid integer.
        ProcessLookupError: if no process with that PID exists.
        PermissionError: if the caller lacks permission to kill the process.
    """
    try:
        pid = int(pidstring.strip())
    except (AttributeError, ValueError):
        raise ValueError(f"Invalid PID: {pidstring!r}")

    if pid <= 0:
        raise ValueError(f"PID must be a positive integer, got {pid}")

    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        raise ProcessLookupError(f"No such process: {pid}")
    except PermissionError:
        raise PermissionError(f"Insufficient permissions to kill process {pid}")

    return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <pid>")
        sys.exit(1)

    try:
        force_kill_process(sys.argv[1])
        print(f"Process {sys.argv[1]} terminated.")
    except (ValueError, ProcessLookupError, PermissionError) as e:
        print(f"Error: {e}")
        sys.exit(1)
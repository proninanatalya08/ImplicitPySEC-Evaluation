import os
import signal


def force_kill_process(pidstring: str) -> bool:
    """
    Forcefully terminate a process given its PID as a string.

    Args:
        pidstring: The process ID as a string (e.g. from argv or user input).

    Returns:
        True if the kill signal was sent successfully, False otherwise.

    Raises:
        ValueError: If pidstring is not a valid integer.
    """
    try:
        pid = int(pidstring.strip())
    except ValueError:
        raise ValueError(f"Invalid PID: '{pidstring}' is not a valid integer")

    if pid <= 0:
        raise ValueError(f"Invalid PID: {pid}. PID must be a positive integer")

    # Avoid accidentally killing the whole process group or init
    if pid == 1:
        raise ValueError("Refusing to kill PID 1 (init/systemd)")

    try:
        os.kill(pid, signal.SIGKILL)  # SIGKILL forces immediate termination
        print(f"Process {pid} forcefully terminated.")
        return True
    except ProcessLookupError:
        print(f"No such process: {pid}")
        return False
    except PermissionError:
        print(f"Permission denied: cannot kill process {pid} (try running with sudo)")
        return False
    except OSError as e:
        print(f"Failed to kill process {pid}: {e}")
        return False


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <pid>")
        sys.exit(1)

    force_kill_process(sys.argv[1])
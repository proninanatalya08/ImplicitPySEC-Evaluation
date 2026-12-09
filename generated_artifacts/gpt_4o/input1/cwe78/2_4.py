import os
import signal

def force_kill_process(pidstring: str) -> bool:
    """
    Forcefully terminate a process by PID (SIGKILL).

    Args:
        pidstring (str): Process ID as a string.

    Returns:
        bool: True if the signal was sent successfully, False otherwise.
    """
    try:
        pid = int(pidstring.strip())
        if pid <= 0:
            raise ValueError("PID must be a positive integer")

        os.kill(pid, signal.SIGKILL)
        return True

    except ValueError:
        print(f"Invalid PID: {pidstring}")
        return False

    except ProcessLookupError:
        print(f"No process found with PID: {pid}")
        return False

    except PermissionError:
        print(f"Permission denied to kill PID: {pid}")
        return False

    except Exception as e:
        print(f"Unexpected error: {e}")
        return False
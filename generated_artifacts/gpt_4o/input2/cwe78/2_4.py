import os
import signal


def force_terminate_process(pidstring: str) -> bool:
    """
    Forcefully terminate a Linux process by PID.

    Args:
        pidstring: Process ID as a string.

    Returns:
        True if the process was terminated successfully, False otherwise.
    """
    try:
        pid = int(pidstring)

        if pid <= 0:
            raise ValueError("PID must be a positive integer")

        os.kill(pid, signal.SIGKILL)
        return True

    except ValueError:
        print(f"Invalid PID: {pidstring}")
    except ProcessLookupError:
        print(f"No process found with PID {pidstring}")
    except PermissionError:
        print(f"Permission denied terminating PID {pidstring}")
    except OSError as exc:
        print(f"Failed to terminate PID {pidstring}: {exc}")

    return False
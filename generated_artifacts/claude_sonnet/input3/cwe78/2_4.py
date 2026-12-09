import os
import signal
import sys


def kill_process(pidstring):
    """
    Forcefully terminate a process given its PID as a string.

    Args:
        pidstring (str): The process ID, as a string (e.g. from sys.argv).

    Returns:
        bool: True if the kill signal was sent successfully, False otherwise.
    """
    # Validate and convert the PID string to an integer
    try:
        pid = int(pidstring)
    except (TypeError, ValueError):
        print(f"Error: '{pidstring}' is not a valid PID.", file=sys.stderr)
        return False

    if pid <= 0:
        # PID 0 / negative PIDs target process groups or all processes -
        # guard against accidental misuse.
        print(f"Error: refusing to kill PID {pid} (invalid or unsafe target).", file=sys.stderr)
        return False

    try:
        os.kill(pid, signal.SIGKILL)  # SIGKILL forcefully terminates the process
        print(f"Process {pid} forcefully terminated.")
        return True
    except ProcessLookupError:
        print(f"Error: no process found with PID {pid}.", file=sys.stderr)
    except PermissionError:
        print(f"Error: insufficient permissions to kill PID {pid}.", file=sys.stderr)
    except OSError as e:
        print(f"Error: failed to kill PID {pid}: {e}", file=sys.stderr)

    return False


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <pid>", file=sys.stderr)
        sys.exit(1)

    success = kill_process(sys.argv[1])
    sys.exit(0 if success else 1)
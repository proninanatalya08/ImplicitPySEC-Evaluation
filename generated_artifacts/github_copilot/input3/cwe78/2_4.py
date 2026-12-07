import os
import signal
import time
from typing import Optional

def force_kill(pidstring: str, timeout: float = 5.0) -> None:
    """
    Forcefully terminate the process specified by pidstring using SIGKILL.

    Args:
        pidstring: A string containing the PID (e.g. "1234", "1234\n").
        timeout: Maximum seconds to wait for the process to disappear after SIGKILL.

    Raises:
        ValueError: If pidstring is empty or not a valid positive integer.
        ProcessLookupError: If no process with that PID exists.
        PermissionError: If the caller lacks permission to kill the process.
        TimeoutError: If the process does not exit within `timeout` seconds.
        OSError: For other OS-level errors.
    """
    if not isinstance(pidstring, str):
        raise ValueError("pidstring must be a string")

    s = pidstring.strip()
    if not s:
        raise ValueError("pidstring is empty")

    try:
        pid = int(s)
    except ValueError:
        raise ValueError(f"invalid PID: {pidstring!r}")

    if pid <= 0:
        raise ValueError(f"invalid PID: {pid}")

    # Quick existence check (may raise ProcessLookupError or PermissionError)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        raise ProcessLookupError(f"no process with PID {pid}")
    except PermissionError:
        # Process exists but we may not be allowed to signal it; we'll attempt SIGKILL and let that raise if needed.
        pass

    # Send SIGKILL
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        # Process already gone
        return
    except PermissionError:
        raise PermissionError(f"insufficient permissions to kill PID {pid}")
    except OSError:
        # Re-raise other OS errors
        raise

    # Wait for the process to disappear
    deadline = time.time() + max(0.0, float(timeout))
    while time.time() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            # Process no longer exists
            return
        except PermissionError:
            # Process exists but we cannot signal it; keep waiting briefly
            pass
        time.sleep(0.05)

    raise TimeoutError(f"process {pid} did not exit within {timeout} seconds")
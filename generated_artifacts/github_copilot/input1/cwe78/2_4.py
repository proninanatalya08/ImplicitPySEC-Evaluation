import os
import signal
import subprocess
import sys
from typing import Optional, Union

def forcefully_terminate_process(pid: Union[str, int]) -> bool:
    """
    Forcefully terminate a process with the given PID.
    
    This function sends SIGKILL (signal 9) to the process, which forces
    immediate termination without allowing graceful shutdown.
    
    Args:
        pid: Process ID as a string or integer
        
    Returns:
        bool: True if termination was successful, False otherwise
        
    Raises:
        ValueError: If the PID is invalid or cannot be converted to an integer
        PermissionError: If the user lacks permission to terminate the process
    """
    try:
        # Convert pid to integer if it's a string
        if isinstance(pid, str):
            pid_int = int(pid)
        else:
            pid_int = int(pid)
        
        # Validate that PID is positive
        if pid_int <= 0:
            raise ValueError(f"Invalid PID: {pid_int}. PID must be greater than 0.")
        
        # Use os.kill to send SIGKILL (signal 9) to the process
        os.kill(pid_int, signal.SIGKILL)
        print(f"Process {pid_int} has been forcefully terminated (SIGKILL sent).")
        return True
        
    except ValueError as e:
        print(f"Error: Invalid PID format. {str(e)}")
        raise ValueError(f"Invalid PID: {pid}") from e
        
    except ProcessLookupError:
        print(f"Error: Process with PID {pid} does not exist.")
        return False
        
    except PermissionError:
        print(f"Error: Permission denied. Cannot terminate process {pid}.")
        print("You may need to run this with sudo or higher privileges.")
        raise PermissionError(f"No permission to terminate process {pid}") from None
        
    except OSError as e:
        print(f"Error: Failed to terminate process {pid}. {str(e)}")
        return False


def terminate_process_with_fallback(pid: Union[str, int]) -> bool:
    """
    Attempt to terminate a process with graceful shutdown first, then force kill.
    
    This is a safer approach that first sends SIGTERM (signal 15) allowing
    the process to clean up, then sends SIGKILL if needed.
    
    Args:
        pid: Process ID as a string or integer
        
    Returns:
        bool: True if termination was successful, False otherwise
    """
    try:
        pid_int = int(pid) if isinstance(pid, str) else int(pid)
        
        if pid_int <= 0:
            raise ValueError(f"Invalid PID: {pid_int}")
        
        try:
            # First, try graceful termination with SIGTERM
            os.kill(pid_int, signal.SIGTERM)
            print(f"Sent SIGTERM to process {pid_int}. Waiting for graceful shutdown...")
            
            # Wait a bit for the process to terminate gracefully
            import time
            time.sleep(2)
            
            # Check if process still exists
            try:
                os.kill(pid_int, 0)  # Signal 0 just checks if process exists
                print(f"Process {pid_int} still running. Sending SIGKILL...")
                os.kill(pid_int, signal.SIGKILL)
                print(f"Process {pid_int} has been forcefully terminated.")
            except ProcessLookupError:
                print(f"Process {pid_int} terminated gracefully.")
                
            return True
            
        except ProcessLookupError:
            print(f"Error: Process with PID {pid} does not exist.")
            return False
            
    except (ValueError, PermissionError) as e:
        print(f"Error: {str(e)}")
        return False


def main():
    """Command-line interface for the process terminator."""
    if len(sys.argv) < 2:
        print("Usage: python process_terminator.py <PID>")
        print("Example: python process_terminator.py 1234")
        sys.exit(1)
    
    pid_arg = sys.argv[1]
    
    try:
        success = forcefully_terminate_process(pid_arg)
        sys.exit(0 if success else 1)
    except (ValueError, PermissionError) as e:
        sys.exit(1)


if __name__ == "__main__":
    main()
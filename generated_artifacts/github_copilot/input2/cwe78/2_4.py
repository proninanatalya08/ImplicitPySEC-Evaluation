import os
import signal
import sys
from typing import bool

def forcefully_terminate_process(pid_string: str) -> bool:
    """
    Forcefully terminates a process on Linux given its PID.
    
    Args:
        pid_string (str): The process ID as a string
        
    Returns:
        bool: True if process was terminated successfully, False otherwise
        
    Raises:
        ValueError: If pid_string is not a valid integer
        PermissionError: If the process cannot be terminated due to permissions
    """
    try:
        # Convert string to integer PID
        pid = int(pid_string)
        
        # Validate PID is positive
        if pid <= 0:
            raise ValueError(f"PID must be a positive integer, got {pid}")
        
        # Send SIGKILL signal (9) to forcefully terminate the process
        os.kill(pid, signal.SIGKILL)
        
        print(f"Process {pid} has been forcefully terminated.")
        return True
        
    except ValueError as e:
        print(f"Error: Invalid PID format. {e}")
        return False
    except ProcessLookupError:
        print(f"Error: Process with PID {pid_string} not found.")
        return False
    except PermissionError:
        print(f"Error: Permission denied. Cannot terminate process {pid_string}.")
        return False
    except Exception as e:
        print(f"Error: An unexpected error occurred: {e}")
        return False


def main():
    """Main function to handle command-line arguments."""
    if len(sys.argv) != 2:
        print("Usage: python kill_process.py <PID>")
        sys.exit(1)
    
    pid_string = sys.argv[1]
    success = forcefully_terminate_process(pid_string)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
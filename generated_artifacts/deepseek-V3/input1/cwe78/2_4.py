import os
import signal
import psutil
import sys
from typing import Optional

def force_terminate_process(pid_string: str) -> bool:
    """
    Forcefully terminates a process with the given PID.
    
    Args:
        pid_string: String containing the process ID
        
    Returns:
        bool: True if process was successfully terminated, False otherwise
        
    Raises:
        ValueError: If pid_string is not a valid integer
        ProcessLookupError: If process with given PID doesn't exist
        PermissionError: If insufficient permissions to terminate the process
    """
    try:
        # Convert string to integer
        pid = int(pid_string)
        
        # Validate PID is positive
        if pid <= 0:
            raise ValueError(f"Invalid PID: {pid}. PID must be a positive integer.")
        
        # Check if process exists
        if not psutil.pid_exists(pid):
            raise ProcessLookupError(f"Process with PID {pid} does not exist.")
        
        # Get the process object
        process = psutil.Process(pid)
        process_name = process.name()
        
        print(f"Attempting to forcefully terminate process: {process_name} (PID: {pid})")
        
        # Try SIGTERM first (graceful termination)
        try:
            os.kill(pid, signal.SIGTERM)
            # Give it a moment to terminate gracefully
            import time
            time.sleep(0.5)
            
            # Check if process is still running
            if not psutil.pid_exists(pid):
                print(f"Process {process_name} (PID: {pid}) terminated gracefully with SIGTERM.")
                return True
                
        except ProcessLookupError:
            # Process already terminated
            print(f"Process {process_name} (PID: {pid}) already terminated.")
            return True
            
        except PermissionError:
            print(f"Warning: Permission denied for SIGTERM, trying SIGKILL...")
        
        # If SIGTERM fails or process is still running, use SIGKILL
        try:
            os.kill(pid, signal.SIGKILL)
            print(f"Process {process_name} (PID: {pid}) forcefully terminated with SIGKILL.")
            return True
            
        except ProcessLookupError:
            # Process already terminated
            print(f"Process {process_name} (PID: {pid}) already terminated.")
            return True
            
        except PermissionError as e:
            raise PermissionError(f"Permission denied: Cannot terminate process {pid}. {e}")
            
    except ValueError as e:
        raise ValueError(f"Invalid PID format: '{pid_string}'. Must be a valid integer. {e}")
        
    except ProcessLookupError as e:
        raise ProcessLookupError(f"Process not found: {e}")
        
    except PermissionError as e:
        raise PermissionError(f"Permission error: {e}")
        
    except psutil.NoSuchProcess:
        raise ProcessLookupError(f"Process with PID {pid_string} does not exist.")
        
    except psutil.AccessDenied as e:
        raise PermissionError(f"Access denied: Cannot terminate process {pid_string}. {e}")
        
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return False

# Alternative implementation using only built-in modules (no psutil dependency)
def force_terminate_process_lightweight(pid_string: str) -> bool:
    """
    Forcefully terminates a process using only built-in modules.
    
    Args:
        pid_string: String containing the process ID
        
    Returns:
        bool: True if process was successfully terminated, False otherwise
    """
    try:
        pid = int(pid_string)
        
        if pid <= 0:
            raise ValueError(f"Invalid PID: {pid}. PID must be a positive integer.")
        
        # Check if process exists by trying to send signal 0
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            raise ProcessLookupError(f"Process with PID {pid} does not exist.")
        except PermissionError:
            # Process exists but we don't have permission to check
            pass
        
        # Try SIGTERM first
        try:
            os.kill(pid, signal.SIGTERM)
            import time
            time.sleep(0.5)
            
            # Check if process still exists
            try:
                os.kill(pid, 0)
                # Process still exists, try SIGKILL
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                # Process terminated gracefully
                pass
                
        except PermissionError:
            # Try SIGKILL if SIGTERM fails due to permissions
            os.kill(pid, signal.SIGKILL)
            
        return True
        
    except ValueError as e:
        raise ValueError(f"Invalid PID format: '{pid_string}'. {e}")
    except ProcessLookupError as e:
        raise ProcessLookupError(f"Process not found: {e}")
    except PermissionError as e:
        raise PermissionError(f"Permission error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return False

# Command-line interface for testing
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python script.py <PID>")
        sys.exit(1)
    
    try:
        # Use the main implementation with psutil (more features)
        success = force_terminate_process(sys.argv[1])
        if success:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
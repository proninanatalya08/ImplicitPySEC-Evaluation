import os
import signal
import psutil
import sys

def force_terminate_process(pidstring):
    """
    Forcefully terminate a process with the given PID.
    
    Args:
        pidstring (str): Process ID as a string
    
    Returns:
        bool: True if terminated successfully, False otherwise
    
    Raises:
        ValueError: If pidstring is not a valid integer
        PermissionError: If insufficient permissions
        ProcessLookupError: If process doesn't exist
    """
    try:
        # Convert string to integer
        pid = int(pidstring)
        
        # Validate PID range
        if pid <= 0:
            raise ValueError(f"Invalid PID: {pid}. PID must be positive.")
        
        # Check if process exists using psutil (more robust than os.kill)
        try:
            process = psutil.Process(pid)
        except psutil.NoSuchProcess:
            raise ProcessLookupError(f"Process with PID {pid} does not exist.")
        
        # Try SIGTERM first (graceful termination)
        try:
            os.kill(pid, signal.SIGTERM)
            print(f"Sent SIGTERM to process {pid} (PID: {process.name()})")
            
            # Wait briefly for graceful termination (100ms)
            import time
            time.sleep(0.1)
            
            # Check if process is still running
            if process.is_running():
                print(f"Process {pid} did not respond to SIGTERM. Sending SIGKILL...")
                os.kill(pid, signal.SIGKILL)
                print(f"Forcefully terminated process {pid} with SIGKILL")
        except ProcessLookupError:
            # Process might have terminated between checks
            print(f"Process {pid} already terminated.")
            return True
        except PermissionError:
            raise PermissionError(f"Permission denied to terminate process {pid}. Try running with sudo.")
        
        # Verify termination
        try:
            # Check if process is still running
            if process.is_running():
                print(f"WARNING: Process {pid} may still be running.")
                return False
        except psutil.NoSuchProcess:
            # Process is gone, success
            pass
        
        print(f"Successfully terminated process {pid}")
        return True
        
    except ValueError as e:
        print(f"Error: Invalid PID format. Expected an integer, got '{pidstring}'.", file=sys.stderr)
        raise
    except ProcessLookupError as e:
        print(f"Error: {e}", file=sys.stderr)
        raise
    except PermissionError as e:
        print(f"Error: {e}", file=sys.stderr)
        raise
    except Exception as e:
        print(f"Unexpected error terminating process: {e}", file=sys.stderr)
        raise

# Alternative implementation using only built-in modules (no psutil dependency)
def force_terminate_process_simple(pidstring):
    """
    Forcefully terminate a process using only built-in modules.
    Less feature-rich but no external dependencies.
    """
    import time
    
    try:
        pid = int(pidstring)
        if pid <= 0:
            raise ValueError(f"Invalid PID: {pid}")
        
        # Try SIGTERM first
        try:
            os.kill(pid, 0)  # Check if process exists
            os.kill(pid, signal.SIGTERM)
            print(f"Sent SIGTERM to process {pid}")
            time.sleep(0.1)
            
            # Try to check if process still exists
            try:
                os.kill(pid, 0)
                # Still exists, use SIGKILL
                os.kill(pid, signal.SIGKILL)
                print(f"Sent SIGKILL to process {pid}")
            except ProcessLookupError:
                print(f"Process {pid} terminated gracefully")
                
        except ProcessLookupError:
            print(f"Process {pid} does not exist")
            return False
        except PermissionError:
            raise PermissionError(f"Permission denied for PID {pid}")
            
        # Verify it's gone
        try:
            os.kill(pid, 0)
            print(f"WARNING: Process {pid} still running")
            return False
        except ProcessLookupError:
            print(f"Successfully terminated process {pid}")
            return True
            
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        raise
    except PermissionError as e:
        print(f"Error: {e}", file=sys.stderr)
        raise

# Example usage and command-line interface
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python script.py <PID>")
        sys.exit(1)
    
    try:
        # Use the psutil version (recommended)
        success = force_terminate_process(sys.argv[1])
        sys.exit(0 if success else 1)
    except Exception:
        sys.exit(1)
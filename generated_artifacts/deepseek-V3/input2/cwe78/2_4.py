import os
import signal
import psutil
import logging
from typing import Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def force_terminate_process(pid_string: str) -> dict:
    """
    Forcefully terminate a process by PID.
    
    Args:
        pid_string (str): Process ID as a string (e.g., "1234")
    
    Returns:
        dict: Result with status, message, and PID information
    
    Raises:
        ValueError: If PID is invalid or not an integer
        ProcessLookupError: If process doesn't exist
        PermissionError: If permission denied to terminate
    """
    
    result = {
        "success": False,
        "pid": None,
        "message": "",
        "process_name": None
    }
    
    try:
        # Validate and convert PID
        if not pid_string:
            raise ValueError("PID cannot be empty")
        
        try:
            pid = int(pid_string.strip())
        except ValueError:
            raise ValueError(f"Invalid PID format: '{pid_string}'. Must be an integer.")
        
        if pid <= 0:
            raise ValueError(f"Invalid PID: {pid}. Must be a positive integer.")
        
        result["pid"] = pid
        
        # Check if process exists
        try:
            process = psutil.Process(pid)
            process_name = process.name()
            result["process_name"] = process_name
            logger.info(f"Found process: {process_name} (PID: {pid})")
        except psutil.NoSuchProcess:
            raise ProcessLookupError(f"Process with PID {pid} does not exist")
        
        # Attempt to forcefully terminate the process
        try:
            # Send SIGKILL first (most forceful)
            logger.info(f"Sending SIGKILL to process {pid} ({process_name})")
            os.kill(pid, signal.SIGKILL)
            
            # Wait a moment to ensure process is killed
            import time
            time.sleep(0.1)
            
            # Verify process is gone
            if not psutil.pid_exists(pid):
                result["success"] = True
                result["message"] = f"Process {process_name} (PID: {pid}) forcefully terminated with SIGKILL"
                logger.info(result["message"])
            else:
                # If SIGKILL didn't work, try SIGTERM as fallback
                logger.warning(f"SIGKILL didn't terminate process {pid}, trying SIGTERM")
                os.kill(pid, signal.SIGTERM)
                time.sleep(0.1)
                
                if not psutil.pid_exists(pid):
                    result["success"] = True
                    result["message"] = f"Process {process_name} (PID: {pid}) terminated with SIGTERM"
                    logger.info(result["message"])
                else:
                    result["message"] = f"Process {process_name} (PID: {pid}) could not be terminated"
                    logger.warning(result["message"])
                    
        except PermissionError:
            raise PermissionError(f"Permission denied to terminate process {pid} (PID: {pid})")
            
    except (ValueError, ProcessLookupError, PermissionError) as e:
        result["message"] = str(e)
        logger.error(result["message"])
        raise
    except Exception as e:
        result["message"] = f"Unexpected error: {str(e)}"
        logger.error(result["message"])
        raise
    
    return result


# Alternative version using subprocess (no psutil dependency)
def force_terminate_process_alt(pid_string: str) -> dict:
    """
    Forcefully terminate a process using subprocess and kill command.
    This version doesn't require psutil.
    
    Args:
        pid_string (str): Process ID as a string
    
    Returns:
        dict: Result with status and message
    """
    import subprocess
    import time
    
    result = {
        "success": False,
        "pid": None,
        "message": ""
    }
    
    try:
        pid = int(pid_string.strip())
        result["pid"] = pid
        
        # Check if process exists using 'ps'
        check_cmd = f"ps -p {pid} > /dev/null 2>&1"
        if os.system(check_cmd) != 0:
            raise ProcessLookupError(f"Process with PID {pid} does not exist")
        
        # Forcefully kill with SIGKILL
        kill_cmd = f"kill -9 {pid} 2>&1"
        result_code = os.system(kill_cmd)
        
        if result_code == 0:
            time.sleep(0.1)
            # Verify it's gone
            if os.system(check_cmd) != 0:
                result["success"] = True
                result["message"] = f"Process PID {pid} forcefully terminated"
            else:
                result["message"] = f"Process PID {pid} may still be running"
        else:
            result["message"] = f"Failed to terminate process {pid}. Error code: {result_code}"
            
    except ValueError:
        result["message"] = f"Invalid PID format: '{pid_string}'"
        raise
    except ProcessLookupError as e:
        result["message"] = str(e)
        raise
    except Exception as e:
        result["message"] = f"Error terminating process: {str(e)}"
        raise
    
    return result


# Example usage
if __name__ == "__main__":
    # Example: Force terminate process with PID 1234
    try:
        # Using psutil version (recommended)
        result = force_terminate_process("1234")
        print(f"Success: {result['success']}")
        print(f"Message: {result['message']}")
        
        # Or using alternative version
        # result = force_terminate_process_alt("1234")
        
    except ValueError as e:
        print(f"Invalid PID: {e}")
    except ProcessLookupError as e:
        print(f"Process not found: {e}")
    except PermissionError as e:
        print(f"Permission denied: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
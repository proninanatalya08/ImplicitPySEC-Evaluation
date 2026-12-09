#!/usr/bin/env python3
"""
Service Status Checker
Reads a service name from stdin and displays its current status.
Supports systemd (systemctl) and sysvinit (service) systems.
"""

import subprocess
import sys
import os

def get_service_status(service_name):
    """
    Check the status of a service using available init system.
    Returns a tuple (status_message, exit_code)
    """
    
    # Try systemd first (most modern Linux distributions)
    try:
        # Check if systemctl is available
        subprocess.run(['which', 'systemctl'], 
                      capture_output=True, 
                      check=True,
                      timeout=2)
        
        # Use systemctl to get service status
        result = subprocess.run(
            ['systemctl', 'status', service_name],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            # Service is running
            return f"? Service '{service_name}' is RUNNING", 0
        elif result.returncode == 3:
            # Service is not running
            return f"? Service '{service_name}' is STOPPED", 3
        elif result.returncode == 4:
            # Service not found
            return f"? Service '{service_name}' does not exist", 4
        else:
            # Other error
            return f"? Service '{service_name}' status unknown (code: {result.returncode})", result.returncode
            
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    # Fallback to sysvinit (service command)
    try:
        # Check if service command is available
        subprocess.run(['which', 'service'], 
                      capture_output=True, 
                      check=True,
                      timeout=2)
        
        # Use service to get status
        result = subprocess.run(
            ['service', service_name, 'status'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            return f"? Service '{service_name}' is RUNNING", 0
        else:
            # For sysvinit, non-zero exit could mean stopped or not found
            if "unrecognized service" in result.stderr.lower():
                return f"? Service '{service_name}' does not exist", 1
            else:
                return f"? Service '{service_name}' is STOPPED or not running", 1
            
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    # If we get here, no init system was found
    return f"? Unable to check service status - no supported init system found", 1

def main():
    """Main function to read service name and display status"""
    
    # Check if we're running with sufficient privileges
    if os.geteuid() != 0:
        print("? Note: Running without root privileges may show limited information", file=sys.stderr)
    
    # Read service name from standard input
    try:
        service_name = sys.stdin.read().strip()
        if not service_name:
            # If no input from stdin, prompt user
            service_name = input("Enter service name: ").strip()
        
        if not service_name:
            print("? Error: No service name provided", file=sys.stderr)
            sys.exit(1)
        
        # Get and display service status
        status_message, exit_code = get_service_status(service_name)
        print(status_message)
        
        # Exit with appropriate code
        sys.exit(exit_code)
        
    except KeyboardInterrupt:
        print("\n? Operation cancelled", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"? Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
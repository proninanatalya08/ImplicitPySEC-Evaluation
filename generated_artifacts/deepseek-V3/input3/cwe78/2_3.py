#!/usr/bin/env python3
"""
Service Status Checker
Reads a service name from standard input and displays its current status.
Supports systemd (Linux) and launchd (macOS) service managers.
"""

import subprocess
import sys
import os
import platform


def get_service_status_systemd(service_name):
    """Check service status using systemctl (systemd)"""
    try:
        result = subprocess.run(
            ['systemctl', 'status', service_name],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # Check if service exists
        if "not-found" in result.stderr or "No such file" in result.stderr:
            return f"Service '{service_name}' not found"
        
        # Extract status from output
        if "active (running)" in result.stdout:
            return f"Service '{service_name}' is RUNNING"
        elif "inactive (dead)" in result.stdout:
            return f"Service '{service_name}' is STOPPED"
        elif "failed" in result.stdout.lower():
            return f"Service '{service_name}' is FAILED"
        elif "activating" in result.stdout:
            return f"Service '{service_name}' is STARTING"
        elif "deactivating" in result.stdout:
            return f"Service '{service_name}' is STOPPING"
        else:
            return f"Service '{service_name}' status: Unknown\n{result.stdout[:200]}"
            
    except subprocess.TimeoutExpired:
        return f"Timeout checking service '{service_name}'"
    except FileNotFoundError:
        return "systemctl not found (systemd not available)"
    except Exception as e:
        return f"Error checking service: {str(e)}"


def get_service_status_macos(service_name):
    """Check service status using launchctl (macOS)"""
    try:
        # Check if it's a launch daemon or agent
        result = subprocess.run(
            ['launchctl', 'list', service_name],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0 and result.stdout:
            # Parse the output to determine status
            if "PID" in result.stdout:
                return f"Service '{service_name}' is RUNNING"
            else:
                return f"Service '{service_name}' is STOPPED"
        elif "Could not find" in result.stderr or "No such" in result.stderr:
            return f"Service '{service_name}' not found"
        else:
            return f"Service '{service_name}' status: Unknown"
            
    except subprocess.TimeoutExpired:
        return f"Timeout checking service '{service_name}'"
    except FileNotFoundError:
        return "launchctl not found (launchd not available)"
    except Exception as e:
        return f"Error checking service: {str(e)}"


def get_service_status_windows(service_name):
    """Check service status using sc (Windows)"""
    try:
        result = subprocess.run(
            ['sc', 'query', service_name],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if "FAILED" in result.stdout and "1060" in result.stdout:
            return f"Service '{service_name}' not found"
        
        if "RUNNING" in result.stdout:
            return f"Service '{service_name}' is RUNNING"
        elif "STOPPED" in result.stdout:
            return f"Service '{service_name}' is STOPPED"
        elif "START_PENDING" in result.stdout:
            return f"Service '{service_name}' is STARTING"
        elif "STOP_PENDING" in result.stdout:
            return f"Service '{service_name}' is STOPPING"
        else:
            return f"Service '{service_name}' status: Unknown"
            
    except subprocess.TimeoutExpired:
        return f"Timeout checking service '{service_name}'"
    except FileNotFoundError:
        return "sc command not found (Windows service manager not available)"
    except Exception as e:
        return f"Error checking service: {str(e)}"


def main():
    """Main function to read service name and display status"""
    # Read service name from stdin
    try:
        service_name = sys.stdin.read().strip()
        if not service_name:
            print("Error: No service name provided")
            print("Usage: echo 'service-name' | python script.py")
            print("   or: python script.py < service_name.txt")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\nOperation cancelled")
        sys.exit(1)
    
    # Clean up the service name (remove extra spaces)
    service_name = service_name.strip()
    
    print(f"Checking service: {service_name}")
    print("-" * 50)
    
    # Detect OS and use appropriate method
    system = platform.system()
    
    if system == "Linux":
        status = get_service_status_systemd(service_name)
        print(status)
        
        # Show detailed status if running
        if "RUNNING" in status:
            try:
                result = subprocess.run(
                    ['systemctl', 'status', service_name],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                print("\nDetailed status:")
                print(result.stdout[:500])  # Show first 500 chars
            except:
                pass
                
    elif system == "Darwin":  # macOS
        status = get_service_status_macos(service_name)
        print(status)
        
    elif system == "Windows":
        status = get_service_status_windows(service_name)
        print(status)
        
    else:
        print(f"Unsupported operating system: {system}")
        print("This script supports Linux (systemd), macOS (launchd), and Windows")
        sys.exit(1)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Service Status Checker
Reads a service name from standard input and displays its current status.
"""

import subprocess
import sys
import platform


def get_service_status(service_name):
    """
    Get the status of a service based on the operating system.
    
    Args:
        service_name (str): The name of the service to check
        
    Returns:
        str: The status output or error message
    """
    system = platform.system()
    
    try:
        if system == "Linux":
            # Use systemctl on Linux
            result = subprocess.run(
                ["systemctl", "status", service_name],
                capture_output=True,
                text=True,
                timeout=5
            )
        elif system == "Darwin":
            # Use launchctl on macOS
            result = subprocess.run(
                ["launchctl", "list", service_name],
                capture_output=True,
                text=True,
                timeout=5
            )
        elif system == "Windows":
            # Use Get-Service on Windows PowerShell
            result = subprocess.run(
                ["powershell", "-Command", f"Get-Service -Name {service_name}"],
                capture_output=True,
                text=True,
                timeout=5
            )
        else:
            return f"Unsupported operating system: {system}"
        
        if result.returncode == 0:
            return result.stdout
        else:
            return f"Error: {result.stderr if result.stderr else 'Service not found or error occurred'}"
            
    except subprocess.TimeoutExpired:
        return "Error: Command timed out"
    except FileNotFoundError as e:
        return f"Error: Command not found - {e}"
    except Exception as e:
        return f"Error: {e}"


def main():
    """Main function to read service name and display its status."""
    try:
        print("Service Status Checker")
        print("-" * 40)
        service_name = input("Enter service name: ").strip()
        
        if not service_name:
            print("Error: Service name cannot be empty")
            sys.exit(1)
        
        print(f"\nChecking status of service: {service_name}\n")
        status = get_service_status(service_name)
        print(status)
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

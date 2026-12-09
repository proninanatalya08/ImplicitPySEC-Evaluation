#!/usr/bin/env python3
"""
Service Status Checker

This script reads a service name from standard input and displays the current
status of that service using systemctl (on Linux systems).
"""

import subprocess
import sys


def get_service_status(service_name):
    """
    Get the current status of a service.
    
    Args:
        service_name (str): The name of the service to check
        
    Returns:
        tuple: (status_code, output_text)
            - status_code: 0 if successful, non-zero otherwise
            - output_text: The status information or error message
    """
    try:
        # Run systemctl status command
        result = subprocess.run(
            ['systemctl', 'status', service_name],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        return result.returncode, result.stdout + result.stderr
        
    except FileNotFoundError:
        return 1, "Error: 'systemctl' command not found. This script requires a Linux system with systemd."
    except subprocess.TimeoutExpired:
        return 1, "Error: Command timed out while checking service status."
    except Exception as e:
        return 1, f"Error: {str(e)}"


def main():
    """Main function to read service name and display its status."""
    try:
        # Read service name from standard input
        print("Enter service name: ", end='', flush=True)
        service_name = input().strip()
        
        # Validate input
        if not service_name:
            print("Error: Service name cannot be empty.")
            sys.exit(1)
        
        # Get and display service status
        status_code, output = get_service_status(service_name)
        
        print("\n" + "=" * 60)
        print(f"Status of service: {service_name}")
        print("=" * 60)
        print(output)
        
        sys.exit(status_code)
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(130)
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

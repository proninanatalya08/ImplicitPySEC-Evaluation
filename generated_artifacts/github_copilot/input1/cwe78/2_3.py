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
        dict: A dictionary containing 'status', 'is_active', and 'output'
    """
    system = platform.system()
    
    try:
        if system == "Linux":
            # Use systemctl for Linux
            result = subprocess.run(
                ["systemctl", "is-active", service_name],
                capture_output=True,
                text=True,
                timeout=5
            )
            is_active = result.returncode == 0
            
            # Get detailed status
            detail_result = subprocess.run(
                ["systemctl", "status", service_name],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            return {
                "status": "active" if is_active else "inactive",
                "is_active": is_active,
                "output": detail_result.stdout
            }
            
        elif system == "Darwin":  # macOS
            # Use launchctl for macOS
            result = subprocess.run(
                ["launchctl", "list"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            service_found = service_name in result.stdout
            return {
                "status": "found" if service_found else "not found",
                "is_active": service_found,
                "output": result.stdout
            }
            
        elif system == "Windows":
            # Use sc query for Windows
            result = subprocess.run(
                ["sc", "query", service_name],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            is_running = result.returncode == 0 and "RUNNING" in result.stdout
            return {
                "status": "running" if is_running else "stopped",
                "is_active": is_running,
                "output": result.stdout
            }
        else:
            return {
                "status": "unknown",
                "is_active": False,
                "output": f"Unsupported operating system: {system}"
            }
            
    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "is_active": False,
            "output": f"Timeout while checking service '{service_name}'"
        }
    except FileNotFoundError as e:
        return {
            "status": "error",
            "is_active": False,
            "output": f"Required command not found: {e}"
        }
    except Exception as e:
        return {
            "status": "error",
            "is_active": False,
            "output": f"Error checking service: {e}"
        }


def main():
    """Main function to read service name and display status."""
    try:
        print("Service Status Checker")
        print("-" * 40)
        service_name = input("Enter service name: ").strip()
        
        if not service_name:
            print("Error: Service name cannot be empty")
            sys.exit(1)
        
        print(f"\nChecking status of service: {service_name}")
        print("-" * 40)
        
        result = get_service_status(service_name)
        
        print(f"Status: {result['status'].upper()}")
        print(f"Active: {'Yes' if result['is_active'] else 'No'}")
        print("\nDetails:")
        print(result['output'] if result['output'] else "No additional details available")
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

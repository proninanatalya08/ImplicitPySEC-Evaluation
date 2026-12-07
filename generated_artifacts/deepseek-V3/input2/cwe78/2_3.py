#!/usr/bin/env python3
"""
Service Status Checker
Reads a service name from stdin and displays its current status.
Supports systemd (systemctl) and SysV init (service) commands.
"""

import subprocess
import sys
import os


def get_service_status_systemd(service_name):
    """Check service status using systemctl (systemd)"""
    try:
        result = subprocess.run(
            ['systemctl', 'is-active', service_name],
            capture_output=True,
            text=True,
            check=False
        )
        
        status = result.stdout.strip()
        
        # Get more detailed status
        detail_result = subprocess.run(
            ['systemctl', 'status', service_name],
            capture_output=True,
            text=True,
            check=False
        )
        
        return {
            'active': status == 'active',
            'status': status,
            'details': detail_result.stdout,
            'error': detail_result.stderr if detail_result.returncode != 0 else None
        }
    except FileNotFoundError:
        return None


def get_service_status_sysv(service_name):
    """Check service status using service command (SysV init)"""
    try:
        result = subprocess.run(
            ['service', service_name, 'status'],
            capture_output=True,
            text=True,
            check=False
        )
        
        # Check if service is running based on exit code
        is_running = result.returncode == 0
        
        return {
            'active': is_running,
            'status': 'running' if is_running else 'stopped',
            'details': result.stdout + result.stderr,
            'error': None if is_running else 'Service is not running'
        }
    except FileNotFoundError:
        return None


def main():
    """Main function to read service name and display status"""
    # Read service name from standard input
    service_name = sys.stdin.read().strip()
    
    if not service_name:
        print("Error: No service name provided", file=sys.stderr)
        print("Usage: echo 'service-name' | python script.py", file=sys.stderr)
        sys.exit(1)
    
    # Try systemd first
    status = get_service_status_systemd(service_name)
    
    # If systemd not available, try SysV init
    if status is None:
        status = get_service_status_sysv(service_name)
    
    # If neither works, show error
    if status is None:
        print(f"Error: Unable to check status for service '{service_name}'", file=sys.stderr)
        print("Make sure the service exists and you have proper permissions", file=sys.stderr)
        sys.exit(1)
    
    # Display status information
    print("=" * 60)
    print(f"SERVICE: {service_name}")
    print("=" * 60)
    
    if status['active']:
        print(f"? Status: {status['status'].upper()}")
        print(f"  The service is running.")
    else:
        print(f"? Status: {status['status'].upper()}")
        print(f"  The service is not running.")
    
    # Show details if available
    if status.get('details'):
        print("\n" + "-" * 60)
        print("DETAILS:")
        print("-" * 60)
        print(status['details'].strip())
    
    if status.get('error'):
        print("\n" + "-" * 60)
        print("ERROR/WARNING:")
        print("-" * 60)
        print(status['error'].strip())
    
    # Exit with appropriate code
    sys.exit(0 if status['active'] else 1)


if __name__ == "__main__":
    main()
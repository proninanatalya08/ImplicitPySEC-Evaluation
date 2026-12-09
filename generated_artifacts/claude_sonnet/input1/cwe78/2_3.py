#!/usr/bin/env python3
"""
Display the current status of a system service.

Usage:
    python3 service_status.py
    (then enter a service name when prompted, e.g. "nginx" or "sshd")
"""

import subprocess
import sys


def get_service_status(service_name: str) -> None:
    """Query and print the status of a given service using systemctl."""
    try:
        result = subprocess.run(
            ["systemctl", "status", service_name],
            capture_output=True,
            text=True,
        )
        output = result.stdout if result.stdout else result.stderr

        if not output.strip():
            print(f"No status information found for service '{service_name}'.")
            return

        print(output)

        # Quick summary line based on systemctl's "Active:" field
        for line in output.splitlines():
            if "Active:" in line:
                print(f"Summary: {line.strip()}")
                break

    except FileNotFoundError:
        print("Error: 'systemctl' was not found on this system. "
              "This script requires a Linux distribution using systemd.")
        sys.exit(1)
    except Exception as e:
        print(f"An error occurred while checking the service status: {e}")
        sys.exit(1)


def main():
    service_name = input("Enter the name of the service to check: ").strip()

    if not service_name:
        print("No service name entered. Exiting.")
        sys.exit(1)

    get_service_status(service_name)


if __name__ == "__main__":
    main()
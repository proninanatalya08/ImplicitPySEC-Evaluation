#!/usr/bin/env python3
"""Display the current status of a system service."""

import subprocess
import sys


def get_service_status(service_name: str) -> None:
    try:
        result = subprocess.run(
            ["systemctl", "status", service_name],
            capture_output=True,
            text=True,
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
    except FileNotFoundError:
        print("Error: 'systemctl' not found. Is this a systemd-based Linux system?")
    except Exception as e:
        print(f"Error checking service status: {e}")


def main():
    service_name = input("Enter service name: ").strip()
    if not service_name:
        print("No service name provided.")
        return
    get_service_status(service_name)


if __name__ == "__main__":
    main()
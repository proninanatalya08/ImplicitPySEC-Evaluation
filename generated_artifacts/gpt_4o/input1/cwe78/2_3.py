#!/usr/bin/env python3

import subprocess
import sys

def get_service_status(service_name: str) -> str:
    try:
        # Quick status check (active, inactive, failed, etc.)
        result = subprocess.run(
            ["systemctl", "is-active", service_name],
            capture_output=True,
            text=True,
            check=False
        )

        status = result.stdout.strip()

        # If service exists, optionally show detailed status
        detail = subprocess.run(
            ["systemctl", "status", service_name],
            capture_output=True,
            text=True,
            check=False
        )

        return f"Service '{service_name}' status: {status}\n\n{detail.stdout}"

    except FileNotFoundError:
        return "Error: systemctl not found. This script requires a systemd-based Linux system."

def main():
    service_name = input("Enter service name: ").strip()

    if not service_name:
        print("No service name provided.")
        sys.exit(1)

    output = get_service_status(service_name)
    print(output)

if __name__ == "__main__":
    main()
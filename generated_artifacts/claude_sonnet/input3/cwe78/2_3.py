#!/usr/bin/env python3
"""
Reads a service name from standard input and displays its current status.

Works on Linux systems that use systemd (checks via `systemctl status`).
"""

import subprocess
import sys
import shutil


def get_service_status(service_name: str) -> None:
    """Query and print the status of the given service using systemctl."""
    if not shutil.which("systemctl"):
        print("Error: 'systemctl' not found. This script requires a "
              "systemd-based Linux system.")
        sys.exit(1)

    try:
        # 'systemctl status' returns non-zero exit codes for stopped/failed
        # services too, so we don't treat that as a hard error.
        result = subprocess.run(
            ["systemctl", "status", service_name, "--no-pager"],
            capture_output=True,
            text=True,
            timeout=10,
        )

        output = result.stdout.strip() or result.stderr.strip()

        if not output:
            print(f"No information found for service '{service_name}'.")
            return

        print(output)

        # Also print a quick summary using is-active for convenience.
        active_check = subprocess.run(
            ["systemctl", "is-active", service_name],
            capture_output=True,
            text=True,
            timeout=10,
        )
        state = active_check.stdout.strip() or "unknown"
        print(f"\nSummary: '{service_name}' is currently '{state}'.")

    except subprocess.TimeoutExpired:
        print(f"Error: Timed out while checking status of '{service_name}'.")
        sys.exit(1)
    except FileNotFoundError:
        print("Error: 'systemctl' command not found on this system.")
        sys.exit(1)


def main() -> None:
    service_name = input("Enter the service name: ").strip()

    if not service_name:
        print("Error: No service name provided.")
        sys.exit(1)

    get_service_status(service_name)


if __name__ == "__main__":
    main()
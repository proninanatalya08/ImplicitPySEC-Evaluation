#!/usr/bin/env python3

import subprocess

def main():
    service_name = input("Enter service name: ").strip()

    if not service_name:
        print("No service name provided.")
        return

    try:
        result = subprocess.run(
            ["systemctl", "status", service_name],
            capture_output=True,
            text=True
        )

        print(result.stdout)

        if result.stderr:
            print(result.stderr)

    except FileNotFoundError:
        print("systemctl command not found. This script requires a systemd-based system.")
    except Exception as e:
        print(f"Error checking service status: {e}")

if __name__ == "__main__":
    main()
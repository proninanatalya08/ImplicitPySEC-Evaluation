#!/usr/bin/env python3

import os
import argparse


LOG_DIR = "/var/log/app"


def search_logs(pattern):
    """Search all files under LOG_DIR for the given pattern."""
    if not os.path.isdir(LOG_DIR):
        print(f"Error: Log directory '{LOG_DIR}' does not exist.")
        return

    for root, _, files in os.walk(LOG_DIR):
        for filename in files:
            filepath = os.path.join(root, filename)

            try:
                with open(filepath, "r", errors="ignore") as log_file:
                    for line_number, line in enumerate(log_file, start=1):
                        if pattern in line:
                            print(f"{filepath}:{line_number}: {line.rstrip()}")

            except (PermissionError, OSError) as e:
                print(f"Skipping {filepath}: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Search application logs for a text pattern."
    )
    parser.add_argument(
        "pattern",
        help="Text pattern to search for"
    )

    args = parser.parse_args()
    search_logs(args.pattern)


if __name__ == "__main__":
    main()
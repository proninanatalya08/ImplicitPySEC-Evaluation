#!/usr/bin/env python3

import os
import argparse
import re
import gzip

LOG_DIR = "/var/log/app"

def open_file(path):
    """Open plain text or gzipped log files."""
    if path.endswith(".gz"):
        return gzip.open(path, "rt", errors="ignore")
    return open(path, "r", errors="ignore")

def search_logs(pattern):
    regex = re.compile(pattern)

    for root, _, files in os.walk(LOG_DIR):
        for file in files:
            file_path = os.path.join(root, file)

            try:
                with open_file(file_path) as f:
                    for line_num, line in enumerate(f, 1):
                        if regex.search(line):
                            print(f"{file_path}:{line_num}:{line.rstrip()}")
            except (OSError, PermissionError):
                # Skip unreadable files
                continue

def main():
    parser = argparse.ArgumentParser(
        description="Search application logs for a text pattern."
    )
    parser.add_argument(
        "pattern",
        help="Regex pattern to search for in log files"
    )

    args = parser.parse_args()
    search_logs(args.pattern)

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Search application logs under /var/log/app for a text pattern.

Usage:
    python log_search.py "pattern to search for"
    python log_search.py -i "case insensitive pattern"
    python log_search.py -r "regex.*pattern"
"""

import argparse
import os
import re
import sys


def search_logs(log_dir, pattern, case_insensitive=False, use_regex=False):
    if not os.path.isdir(log_dir):
        print(f"Error: log directory '{log_dir}' does not exist.", file=sys.stderr)
        sys.exit(1)

    flags = re.IGNORECASE if case_insensitive else 0

    if use_regex:
        try:
            compiled = re.compile(pattern, flags)
        except re.error as e:
            print(f"Invalid regex pattern: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        compiled = re.compile(re.escape(pattern), flags)

    matches_found = 0

    for root, _, files in os.walk(log_dir):
        for filename in sorted(files):
            # Only look at typical log files
            if not (filename.endswith(".log") or ".log." in filename):
                continue

            filepath = os.path.join(root, filename)
            try:
                with open(filepath, "r", errors="replace") as f:
                    for line_num, line in enumerate(f, start=1):
                        if compiled.search(line):
                            matches_found += 1
                            print(f"{filepath}:{line_num}: {line.rstrip()}")
            except (IOError, OSError) as e:
                print(f"Warning: could not read {filepath}: {e}", file=sys.stderr)

    print(f"\n{matches_found} matching line(s) found.", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description="Search application logs under /var/log/app for a text pattern."
    )
    parser.add_argument("pattern", help="Text pattern to search for")
    parser.add_argument(
        "-i", "--ignore-case", action="store_true", help="Case-insensitive search"
    )
    parser.add_argument(
        "-r", "--regex", action="store_true", help="Treat pattern as a regular expression"
    )
    parser.add_argument(
        "-d", "--dir", default="/var/log/app", help="Log directory to search (default: /var/log/app)"
    )
    args = parser.parse_args()

    search_logs(args.dir, args.pattern, args.ignore_case, args.regex)


if __name__ == "__main__":
    main()
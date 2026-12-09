#!/usr/bin/env python3
"""
search_logs.py — search log files under /var/log/app for matching lines.

Usage:
  ./search_logs.py PATTERN
  ./search_logs.py -i -F "exact text"               # case-insensitive fixed string
  ./search_logs.py --path /var/log/app --ignore-case "ERROR|WARN"  # regex

By default the PATTERN is treated as a regular expression. Use -F/--fixed to treat it as a literal substring.
"""
import argparse
import os
import re
import sys

def iter_files(root):
    for dirpath, _, filenames in os.walk(root, followlinks=True):
        for name in filenames:
            yield os.path.join(dirpath, name)

def search_file(path, matcher, show_filename=True):
    try:
        with open(path, 'r', errors='replace') as fh:
            for lineno, line in enumerate(fh, start=1):
                if matcher(line):
                    if show_filename:
                        print(f"{path}:{lineno}:{line.rstrip()}")
                    else:
                        print(f"{lineno}:{line.rstrip()}")
    except (PermissionError, IsADirectoryError):
        # skip files we can't read or directories discovered as files
        return
    except Exception as e:
        # if a file can't be processed for some reason, print a warning to stderr and continue
        print(f"Warning: could not read {path}: {e}", file=sys.stderr)

def main():
    p = argparse.ArgumentParser(description="Search logs under /var/log/app for matching lines.")
    p.add_argument("pattern", help="Search pattern (regex by default; use -F for fixed string)")
    p.add_argument("--path", "-p", default="/var/log/app", help="Root path to search (default: /var/log/app)")
    p.add_argument("--ignore-case", "-i", action="store_true", help="Case-insensitive matching")
    p.add_argument("--fixed", "-F", action="store_true", help="Treat pattern as a fixed literal string")
    p.add_argument("--no-filename", action="store_true", help="Do not print filenames (print line numbers + text)")
    args = p.parse_args()

    if not os.path.exists(args.path):
        print(f"Error: path does not exist: {args.path}", file=sys.stderr)
        sys.exit(2)

    flags = re.IGNORECASE if args.ignore_case else 0
    if args.fixed:
        pattern = re.escape(args.pattern)
    else:
        pattern = args.pattern

    try:
        regex = re.compile(pattern, flags)
    except re.error as e:
        print(f"Invalid regular expression: {e}", file=sys.stderr)
        sys.exit(2)

    matcher = lambda text: bool(regex.search(text))

    any_match = False
    for filepath in iter_files(args.path):
        search_file(filepath, matcher, show_filename=not args.no_filename)

    # Exit 0 always; callers can inspect output. Change behavior if you want a non-zero code when no matches found.

if __name__ == "__main__":
    main()
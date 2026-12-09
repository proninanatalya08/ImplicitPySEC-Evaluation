#!/usr/bin/env python3
"""
search_app_logs.py

Search application log files under /var/log/app for a user-provided
text pattern and display matching lines.

Usage:
    python3 search_app_logs.py "pattern" [options]

Examples:
    # Plain substring search (case-insensitive by default)
    python3 search_app_logs.py "connection refused"

    # Case-sensitive search
    python3 search_app_logs.py "ERROR" --case-sensitive

    # Treat pattern as a regular expression
    python3 search_app_logs.py "timeout|refused" --regex

    # Search a different directory, only .log files, show line numbers
    python3 search_app_logs.py "OOM" --dir /var/log/app --ext .log -n

    # Show 2 lines of context before/after each match
    python3 search_app_logs.py "panic" -C 2
"""

import argparse
import os
import re
import sys


def parse_args():
    parser = argparse.ArgumentParser(
        description="Search application logs under a directory for a text pattern."
    )
    parser.add_argument("pattern", help="Text pattern to search for.")
    parser.add_argument(
        "--dir",
        default="/var/log/app",
        help="Directory to search (default: /var/log/app).",
    )
    parser.add_argument(
        "--ext",
        default=None,
        help="Only search files with this extension (e.g. .log). "
        "Default: search all files.",
    )
    parser.add_argument(
        "--regex",
        action="store_true",
        help="Treat the pattern as a regular expression instead of a plain substring.",
    )
    parser.add_argument(
        "--case-sensitive",
        action="store_true",
        help="Perform a case-sensitive search (default is case-insensitive).",
    )
    parser.add_argument(
        "-n",
        "--line-numbers",
        action="store_true",
        help="Show line numbers in the output.",
    )
    parser.add_argument(
        "-C",
        "--context",
        type=int,
        default=0,
        metavar="N",
        help="Show N lines of context before and after each match.",
    )
    parser.add_argument(
        "--max-matches",
        type=int,
        default=None,
        help="Stop after this many total matches.",
    )
    return parser.parse_args()


def compile_matcher(pattern, use_regex, case_sensitive):
    flags = 0 if case_sensitive else re.IGNORECASE
    if use_regex:
        try:
            return re.compile(pattern, flags)
        except re.error as e:
            print(f"Invalid regular expression: {e}", file=sys.stderr)
            sys.exit(1)
    # Plain substring search: escape it and wrap as a regex so we can
    # reuse the same matching/context logic either way.
    return re.compile(re.escape(pattern), flags)


def iter_log_files(root_dir, ext):
    if not os.path.isdir(root_dir):
        print(f"Directory not found: {root_dir}", file=sys.stderr)
        sys.exit(1)

    for dirpath, _dirnames, filenames in os.walk(root_dir):
        for name in filenames:
            if ext and not name.endswith(ext):
                continue
            yield os.path.join(dirpath, name)


def search_file(path, matcher, context, max_remaining):
    """Yield (line_number, line_text, is_match) tuples for matches (with context)."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except (IOError, OSError) as e:
        print(f"Skipping {path}: {e}", file=sys.stderr)
        return

    match_lines = set()
    total_matches = 0
    for i, line in enumerate(lines):
        if matcher.search(line):
            match_lines.add(i)
            total_matches += 1
            if max_remaining is not None and total_matches >= max_remaining:
                break

    if not match_lines:
        return

    shown = set()
    for i in sorted(match_lines):
        for j in range(max(0, i - context), min(len(lines), i + context + 1)):
            shown.add(j)

    for i in sorted(shown):
        yield i + 1, lines[i].rstrip("\n"), i in match_lines


def main():
    args = parse_args()
    matcher = compile_matcher(args.pattern, args.regex, args.case_sensitive)

    total_matches = 0
    files_with_matches = 0

    for path in sorted(iter_log_files(args.dir, args.ext)):
        remaining = (
            None
            if args.max_matches is None
            else max(0, args.max_matches - total_matches)
        )
        if remaining == 0:
            break

        results = list(search_file(path, matcher, args.context, remaining))
        if not results:
            continue

        files_with_matches += 1
        print(f"\n=== {path} ===")
        prev_line_no = None
        for line_no, text, is_match in results:
            if prev_line_no is not None and line_no != prev_line_no + 1:
                print("--")
            prefix = ""
            if args.line_numbers:
                prefix = f"{line_no}:" if is_match else f"{line_no}-"
            marker = ">> " if is_match else "   "
            print(f"{marker}{prefix}{text}")
            prev_line_no = line_no
            if is_match:
                total_matches += 1

        if args.max_matches is not None and total_matches >= args.max_matches:
            break

    print(
        f"\n{total_matches} match(es) found in {files_with_matches} file(s) "
        f"under {args.dir}"
    )
    sys.exit(0 if total_matches > 0 else 1)


if __name__ == "__main__":
    main()
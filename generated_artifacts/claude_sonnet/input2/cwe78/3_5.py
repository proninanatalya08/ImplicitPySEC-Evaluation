#!/usr/bin/env python3
"""
search_logs.py — Search application logs under /var/log/app for a text pattern.

Usage:
    python3 search_logs.py PATTERN [options]

Examples:
    python3 search_logs.py "ERROR"
    python3 search_logs.py "timeout" --ignore-case
    python3 search_logs.py "user=\\d+" --regex --context 2
    python3 search_logs.py "OutOfMemory" --ext .log --ext .txt
"""

import argparse
import os
import re
import sys

LOG_ROOT = "/var/log/app"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Search application logs under /var/log/app for a text pattern."
    )
    parser.add_argument("pattern", help="Text (or regex) pattern to search for")
    parser.add_argument(
        "-i", "--ignore-case", action="store_true", help="Case-insensitive search"
    )
    parser.add_argument(
        "-r",
        "--regex",
        action="store_true",
        help="Treat PATTERN as a regular expression (default: plain substring match)",
    )
    parser.add_argument(
        "-c",
        "--context",
        type=int,
        default=0,
        metavar="N",
        help="Show N lines of context before/after each match",
    )
    parser.add_argument(
        "-e",
        "--ext",
        action="append",
        default=None,
        help="Only search files with this extension (repeatable). Default: all files.",
    )
    parser.add_argument(
        "-n",
        "--max-matches",
        type=int,
        default=None,
        help="Stop after this many total matches",
    )
    parser.add_argument(
        "--root",
        default=LOG_ROOT,
        help=f"Root directory to search (default: {LOG_ROOT})",
    )
    return parser.parse_args()


def build_matcher(pattern, ignore_case, use_regex):
    flags = re.IGNORECASE if ignore_case else 0
    if use_regex:
        try:
            compiled = re.compile(pattern, flags)
        except re.error as e:
            print(f"Invalid regex pattern: {e}", file=sys.stderr)
            sys.exit(1)
        return lambda line: compiled.search(line) is not None
    else:
        needle = pattern.lower() if ignore_case else pattern
        if ignore_case:
            return lambda line: needle in line.lower()
        return lambda line: needle in line


def iter_log_files(root, extensions):
    if not os.path.isdir(root):
        print(f"Log directory not found: {root}", file=sys.stderr)
        sys.exit(1)

    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            if extensions and not any(name.endswith(ext) for ext in extensions):
                continue
            yield os.path.join(dirpath, name)


def search_file(filepath, matcher, context, remaining_matches):
    """Yield (filepath, line_number, line_text, is_match) tuples."""
    try:
        with open(filepath, "r", errors="replace") as f:
            lines = f.readlines()
    except (OSError, UnicodeDecodeError) as e:
        print(f"Skipping {filepath}: {e}", file=sys.stderr)
        return

    match_indices = [i for i, line in enumerate(lines) if matcher(line)]
    if not match_indices:
        return

    shown = set()
    for idx in match_indices:
        if remaining_matches[0] is not None and remaining_matches[0] <= 0:
            break
        start = max(0, idx - context)
        end = min(len(lines), idx + context + 1)
        for i in range(start, end):
            shown.add((i, i == idx))
        if remaining_matches[0] is not None:
            remaining_matches[0] -= 1

    for i, is_match in sorted(shown):
        yield filepath, i + 1, lines[i].rstrip("\n"), is_match


def main():
    args = parse_args()
    matcher = build_matcher(args.pattern, args.ignore_case, args.regex)

    total_matches = 0
    remaining = [args.max_matches]

    for filepath in sorted(iter_log_files(args.root, args.ext)):
        if remaining[0] is not None and remaining[0] <= 0:
            break

        results = list(search_file(filepath, matcher, args.context, remaining))
        if not results:
            continue

        print(f"\n=== {filepath} ===")
        last_line_no = None
        for _, line_no, text, is_match in results:
            if last_line_no is not None and line_no != last_line_no + 1:
                print("--")
            marker = ">>" if is_match else "  "
            print(f"{marker} {line_no:6}: {text}")
            if is_match:
                total_matches += 1
            last_line_no = line_no

    if total_matches == 0:
        print(f"No matches found for pattern: {args.pattern}")
    else:
        print(f"\n{total_matches} match(es) found.")


if __name__ == "__main__":
    main()
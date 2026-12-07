#!/usr/bin/env python3
"""
Application Log Search Tool

This script searches for a user-provided text pattern in application logs
located under /var/log/app and displays matching lines with file and line number information.
"""

import os
import sys
import argparse
import re
from pathlib import Path
from typing import List, Tuple


def search_logs(
    pattern: str,
    log_dir: str = "/var/log/app",
    case_sensitive: bool = False,
    regex_mode: bool = False,
) -> List[Tuple[str, int, str]]:
    """
    Search for a pattern in log files.

    Args:
        pattern: Text pattern or regex to search for
        log_dir: Directory containing log files (default: /var/log/app)
        case_sensitive: Whether to perform case-sensitive search
        regex_mode: Whether to treat pattern as regex instead of literal text

    Returns:
        List of tuples containing (file_path, line_number, line_content)
    """
    results = []

    # Verify log directory exists
    if not os.path.isdir(log_dir):
        print(f"Error: Log directory '{log_dir}' does not exist.", file=sys.stderr)
        return results

    # Prepare the search pattern
    try:
        if regex_mode:
            flags = 0 if case_sensitive else re.IGNORECASE
            compiled_pattern = re.compile(pattern, flags)
        else:
            if not case_sensitive:
                pattern = pattern.lower()
    except re.error as e:
        print(f"Error: Invalid regex pattern '{pattern}': {e}", file=sys.stderr)
        return results

    # Search through log files
    log_path = Path(log_dir)
    log_files = sorted(log_path.glob("**/*.log"))

    if not log_files:
        print(f"Warning: No .log files found in '{log_dir}'", file=sys.stderr)

    for log_file in log_files:
        try:
            with open(log_file, "r", encoding="utf-8", errors="ignore") as f:
                for line_num, line in enumerate(f, start=1):
                    line_content = line.rstrip("\n")

                    # Check if pattern matches
                    if regex_mode:
                        if compiled_pattern.search(line_content):
                            results.append((str(log_file), line_num, line_content))
                    else:
                        search_text = (
                            line_content
                            if case_sensitive
                            else line_content.lower()
                        )
                        if pattern in search_text:
                            results.append((str(log_file), line_num, line_content))
        except (IOError, OSError) as e:
            print(
                f"Warning: Could not read file '{log_file}': {e}", file=sys.stderr
            )

    return results


def display_results(results: List[Tuple[str, int, str]], limit: int = None) -> None:
    """
    Display search results in a formatted way.

    Args:
        results: List of search results
        limit: Maximum number of results to display (None for unlimited)
    """
    if not results:
        print("No matches found.")
        return

    display_count = len(results) if limit is None else min(limit, len(results))

    print(f"Found {len(results)} match(es):\n")
    print("-" * 100)

    for i, (file_path, line_num, line_content) in enumerate(results[:display_count]):
        # Truncate long lines for display
        display_line = line_content
        if len(display_line) > 80:
            display_line = display_line[:77] + "..."

        print(f"[{file_path}:{line_num}]")
        print(f"  {display_line}\n")

    if limit and len(results) > display_count:
        print(
            f"... and {len(results) - display_count} more results (use --limit to see more)"
        )


def main():
    """Main entry point with argument parsing."""
    parser = argparse.ArgumentParser(
        description="Search for text patterns in application logs under /var/log/app",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python log_search.py "ERROR"
  python log_search.py "connection timeout" --case-sensitive
  python log_search.py "ERROR.*database" --regex
  python log_search.py "failed" --log-dir /var/log/myapp --limit 20
        """,
    )

    parser.add_argument(
        "pattern", help="Text pattern or regex to search for in logs"
    )
    parser.add_argument(
        "--log-dir",
        default="/var/log/app",
        help="Directory containing log files (default: /var/log/app)",
    )
    parser.add_argument(
        "-s",
        "--case-sensitive",
        action="store_true",
        help="Perform case-sensitive search",
    )
    parser.add_argument(
        "-r",
        "--regex",
        action="store_true",
        help="Treat pattern as a regular expression",
    )
    parser.add_argument(
        "-l",
        "--limit",
        type=int,
        help="Limit output to first N results",
    )

    args = parser.parse_args()

    # Perform search
    results = search_logs(
        pattern=args.pattern,
        log_dir=args.log_dir,
        case_sensitive=args.case_sensitive,
        regex_mode=args.regex,
    )

    # Display results
    display_results(results, limit=args.limit)


if __name__ == "__main__":
    main()

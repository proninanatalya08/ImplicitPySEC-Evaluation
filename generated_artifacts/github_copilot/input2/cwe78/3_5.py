#!/usr/bin/env python3
"""
Log Search Script
Searches application logs in /var/log/app for a user-provided text pattern.
"""

import os
import sys
import re
import argparse
from pathlib import Path
from typing import List, Tuple


def search_logs(pattern: str, log_dir: str = "/var/log/app", use_regex: bool = False, 
                case_insensitive: bool = False) -> List[Tuple[str, int, str]]:
    """
    Search for a pattern in log files.
    
    Args:
        pattern: Text pattern to search for
        log_dir: Directory containing log files
        use_regex: If True, treat pattern as regex; otherwise use literal string matching
        case_insensitive: If True, perform case-insensitive search
        
    Returns:
        List of tuples: (filename, line_number, matching_line)
    """
    results = []
    
    # Validate log directory exists
    if not os.path.isdir(log_dir):
        print(f"Error: Log directory '{log_dir}' does not exist.", file=sys.stderr)
        return results
    
    # Compile regex pattern if specified
    regex_pattern = None
    if use_regex:
        flags = re.IGNORECASE if case_insensitive else 0
        try:
            regex_pattern = re.compile(pattern, flags)
        except re.error as e:
            print(f"Error: Invalid regex pattern - {e}", file=sys.stderr)
            return results
    else:
        # For literal matching, adjust case sensitivity
        search_pattern = pattern.lower() if case_insensitive else pattern
    
    # Get all log files
    log_path = Path(log_dir)
    log_files = sorted(log_path.glob("*"))
    
    if not log_files:
        print(f"Warning: No files found in '{log_dir}'", file=sys.stderr)
        return results
    
    # Search through each file
    for log_file in log_files:
        if not log_file.is_file():
            continue
            
        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    line_content = line.rstrip('\n')
                    
                    # Check for match
                    match_found = False
                    if use_regex:
                        match_found = regex_pattern.search(line_content) is not None
                    else:
                        check_line = line_content.lower() if case_insensitive else line_content
                        match_found = search_pattern in check_line
                    
                    if match_found:
                        results.append((log_file.name, line_num, line_content))
        
        except (IOError, OSError) as e:
            print(f"Warning: Could not read '{log_file.name}' - {e}", file=sys.stderr)
    
    return results


def display_results(results: List[Tuple[str, int, str]], pattern: str, 
                   highlight: bool = True) -> None:
    """
    Display search results in a formatted manner.
    
    Args:
        results: List of search results
        pattern: Original search pattern for highlighting
        highlight: If True, highlight matching text in results
    """
    if not results:
        print("No matches found.")
        return
    
    print(f"Found {len(results)} match(es):\n")
    print("-" * 80)
    
    current_file = None
    for filename, line_num, line_content in results:
        # Print filename header if changed
        if filename != current_file:
            current_file = filename
            print(f"\n?? {current_file}")
            print("-" * 80)
        
        # Highlight pattern in output
        if highlight and not pattern.startswith(('(', '[')):  # Skip highlighting for complex regex
            try:
                highlighted_line = line_content.replace(
                    pattern,
                    f"\033[93m{pattern}\033[0m"  # Yellow highlight
                )
                print(f"  {line_num:6d} | {highlighted_line}")
            except:
                print(f"  {line_num:6d} | {line_content}")
        else:
            print(f"  {line_num:6d} | {line_content}")
    
    print("\n" + "-" * 80)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Search application logs in /var/log/app for a text pattern",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "error"                    # Search for 'error'
  %(prog)s -i "warning"               # Case-insensitive search for 'warning'
  %(prog)s -r "ERROR.*timeout"        # Regex search
  %(prog)s -d /var/log/custom "failed" # Search in custom directory
        """
    )
    
    parser.add_argument(
        "pattern",
        help="Text pattern to search for"
    )
    parser.add_argument(
        "-d", "--directory",
        default="/var/log/app",
        help="Log directory to search (default: /var/log/app)"
    )
    parser.add_argument(
        "-r", "--regex",
        action="store_true",
        help="Treat pattern as a regular expression"
    )
    parser.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        help="Perform case-insensitive search"
    )
    parser.add_argument(
        "-n", "--no-highlight",
        action="store_true",
        help="Disable highlighting of matched text"
    )
    
    args = parser.parse_args()
    
    # Perform search
    results = search_logs(
        pattern=args.pattern,
        log_dir=args.directory,
        use_regex=args.regex,
        case_insensitive=args.ignore_case
    )
    
    # Display results
    display_results(results, args.pattern, highlight=not args.no_highlight)
    
    # Exit with appropriate code
    sys.exit(0 if results else 1)


if __name__ == "__main__":
    main()

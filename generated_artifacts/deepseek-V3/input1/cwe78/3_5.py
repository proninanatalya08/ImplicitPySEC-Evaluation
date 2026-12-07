#!/usr/bin/env python3
"""
Application Log Search Utility
Searches for text patterns in application logs under /var/log/app
"""

import os
import sys
import re
import argparse
from pathlib import Path
from typing import List, Optional


def search_logs(log_dir: str, pattern: str, case_sensitive: bool = True, 
                recursive: bool = False, max_results: Optional[int] = None) -> None:
    """
    Search for pattern in log files under the specified directory.
    
    Args:
        log_dir: Directory containing log files
        pattern: Text pattern to search for
        case_sensitive: Whether to perform case-sensitive search
        recursive: Whether to search subdirectories recursively
        max_results: Maximum number of matches to display (None for all)
    """
    
    # Compile regex pattern
    flags = 0 if case_sensitive else re.IGNORECASE
    try:
        regex = re.compile(pattern, flags)
    except re.error as e:
        print(f"Error: Invalid regular expression - {e}", file=sys.stderr)
        sys.exit(1)
    
    # Check if log directory exists
    log_path = Path(log_dir)
    if not log_path.exists():
        print(f"Error: Log directory '{log_dir}' does not exist", file=sys.stderr)
        sys.exit(1)
    
    if not log_path.is_dir():
        print(f"Error: '{log_dir}' is not a directory", file=sys.stderr)
        sys.exit(1)
    
    # Collect all log files
    log_files = []
    
    if recursive:
        # Search recursively through all .log files
        for file_path in log_path.rglob("*.log"):
            if file_path.is_file():
                log_files.append(file_path)
    else:
        # Search only in the top-level directory
        for file_path in log_path.glob("*.log"):
            if file_path.is_file():
                log_files.append(file_path)
    
    if not log_files:
        print(f"No .log files found in '{log_dir}'", file=sys.stderr)
        sys.exit(1)
    
    print(f"Searching for pattern '{pattern}' in {len(log_files)} log file(s)...\n")
    print("-" * 80)
    
    matches_found = 0
    file_count = 0
    
    for log_file in sorted(log_files):
        file_count += 1
        file_matches = 0
        
        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    if regex.search(line):
                        matches_found += 1
                        file_matches += 1
                        
                        # Display the match with file name and line number
                        relative_path = log_file.relative_to(log_dir)
                        print(f"\n[{relative_path}:{line_num}]")
                        print(f"{line.rstrip()}")
                        
                        # Check if we've reached the maximum results limit
                        if max_results and matches_found >= max_results:
                            print(f"\n[Reached maximum results limit of {max_results}]")
                            print("-" * 80)
                            print(f"Total matches found: {matches_found}")
                            return
        
        except PermissionError:
            print(f"Warning: Permission denied reading '{log_file}'", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Error reading '{log_file}': {e}", file=sys.stderr)
        
        if file_matches > 0:
            print(f"\n[{relative_path}]: {file_matches} match(es) found")
    
    # Print summary
    print("-" * 80)
    print(f"\nSearch completed:")
    print(f"  - Total files searched: {file_count}")
    print(f"  - Total matches found: {matches_found}")
    
    if matches_found == 0:
        print("\nNo matches found.")
    else:
        print(f"\nSearch found {matches_found} match(es) in {len(log_files)} log files.")


def main():
    """Main function with argument parsing."""
    parser = argparse.ArgumentParser(
        description="Search for text patterns in application logs under /var/log/app",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "ERROR"                          # Search for ERROR in all .log files
  %(prog)s -i "error"                       # Case-insensitive search
  %(prog)s -r "exception"                   # Search recursively in subdirectories
  %(prog)s -n 10 "failed"                   # Show only first 10 matches
  %(prog)s -i -r -n 20 "connection timeout" # Combined options
        """
    )
    
    parser.add_argument(
        "pattern",
        help="Text pattern to search for (supports regex)"
    )
    
    parser.add_argument(
        "-d", "--directory",
        default="/var/log/app",
        help="Log directory to search (default: /var/log/app)"
    )
    
    parser.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        help="Perform case-insensitive search"
    )
    
    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Search recursively through subdirectories"
    )
    
    parser.add_argument(
        "-n", "--max-results",
        type=int,
        metavar="N",
        help="Limit output to first N matching lines"
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 1.0"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Validate max-results
    if args.max_results is not None and args.max_results <= 0:
        print("Error: --max-results must be a positive integer", file=sys.stderr)
        sys.exit(1)
    
    # Perform the search
    try:
        search_logs(
            log_dir=args.directory,
            pattern=args.pattern,
            case_sensitive=not args.ignore_case,
            recursive=args.recursive,
            max_results=args.max_results
        )
    except KeyboardInterrupt:
        print("\n\nSearch interrupted by user.", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
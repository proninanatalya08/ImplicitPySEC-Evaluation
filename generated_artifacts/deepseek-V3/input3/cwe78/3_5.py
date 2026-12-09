#!/usr/bin/env python3
"""
Log Search Script
Searches application logs under /var/log/app for a user-provided text pattern.
"""

import os
import sys
import re
import argparse
from pathlib import Path
from typing import List, Tuple, Optional


def get_log_files(log_dir: str = "/var/log/app") -> List[Path]:
    """
    Get all log files under the specified directory.
    
    Args:
        log_dir: Directory to search for log files
        
    Returns:
        List of Path objects for log files
    """
    log_path = Path(log_dir)
    
    if not log_path.exists():
        print(f"Error: Directory '{log_dir}' does not exist.", file=sys.stderr)
        return []
    
    if not log_path.is_dir():
        print(f"Error: '{log_dir}' is not a directory.", file=sys.stderr)
        return []
    
    # Find all files (including in subdirectories) that might be log files
    log_files = []
    for file_path in log_path.rglob("*"):
        if file_path.is_file():
            # You can add more extensions or patterns as needed
            if any(file_path.suffix in ['.log', '.txt', '.out', '']):
                log_files.append(file_path)
    
    return sorted(log_files)


def search_in_file(file_path: Path, pattern: str, 
                   case_sensitive: bool = True, 
                   use_regex: bool = False,
                   max_lines: Optional[int] = None) -> List[Tuple[int, str]]:
    """
    Search for a pattern in a file.
    
    Args:
        file_path: Path to the file to search
        pattern: Pattern to search for
        case_sensitive: Whether search should be case-sensitive
        use_regex: Whether to treat pattern as regex
        max_lines: Maximum number of matching lines to return per file
        
    Returns:
        List of tuples (line_number, line_content) for matching lines
    """
    matches = []
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            if use_regex:
                flags = 0 if case_sensitive else re.IGNORECASE
                regex = re.compile(pattern, flags)
            
            for line_num, line in enumerate(file, 1):
                line = line.rstrip('\n')
                
                if use_regex:
                    if regex.search(line):
                        matches.append((line_num, line))
                else:
                    if case_sensitive:
                        if pattern in line:
                            matches.append((line_num, line))
                    else:
                        if pattern.lower() in line.lower():
                            matches.append((line_num, line))
                
                if max_lines and len(matches) >= max_lines:
                    break
    
    except (PermissionError, IOError) as e:
        print(f"Warning: Could not read {file_path}: {e}", file=sys.stderr)
    
    return matches


def display_matches(matches: List[Tuple[Path, List[Tuple[int, str]]]], 
                    max_context: int = 0,
                    show_line_numbers: bool = True):
    """
    Display search results with optional context.
    
    Args:
        matches: List of (file_path, [(line_num, line), ...]) tuples
        max_context: Number of context lines to show before/after match
        show_line_numbers: Whether to display line numbers
    """
    if not matches:
        print("No matches found.")
        return
    
    total_matches = sum(len(lines) for _, lines in matches)
    print(f"Found {total_matches} matching line(s) in {len(matches)} file(s):\n")
    
    for file_path, line_matches in matches:
        if line_matches:
            print(f"{'=' * 80}")
            print(f"File: {file_path}")
            print(f"{'=' * 80}")
            
            for line_num, line in line_matches:
                if show_line_numbers:
                    print(f"{line_num:6d}: {line}")
                else:
                    print(line)
            
            print()


def main():
    parser = argparse.ArgumentParser(
        description="Search application logs under /var/log/app for a pattern."
    )
    parser.add_argument(
        "pattern",
        help="Text pattern to search for"
    )
    parser.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        help="Perform case-insensitive search"
    )
    parser.add_argument(
        "-r", "--regex",
        action="store_true",
        help="Treat pattern as a regular expression"
    )
    parser.add_argument(
        "-d", "--log-dir",
        default="/var/log/app",
        help="Directory to search for log files (default: /var/log/app)"
    )
    parser.add_argument(
        "-n", "--no-line-numbers",
        action="store_true",
        help="Don't display line numbers"
    )
    parser.add_argument(
        "-m", "--max-lines",
        type=int,
        default=None,
        help="Maximum number of matching lines to display per file"
    )
    parser.add_argument(
        "-c", "--context",
        type=int,
        default=0,
        help="Number of context lines to show before/after matches (not implemented)"
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="log-search 1.0"
    )
    
    args = parser.parse_args()
    
    # Check if running with sufficient permissions
    if not os.access(args.log_dir, os.R_OK):
        print(f"Error: Cannot read directory '{args.log_dir}'. "
              "Please check permissions.", file=sys.stderr)
        sys.exit(1)
    
    # Get log files
    log_files = get_log_files(args.log_dir)
    
    if not log_files:
        print("No log files found.", file=sys.stderr)
        sys.exit(1)
    
    print(f"Searching {len(log_files)} log file(s) for pattern: '{args.pattern}'")
    print(f"Log directory: {args.log_dir}")
    print("-" * 80)
    
    # Search through each file
    all_matches = []
    
    for log_file in log_files:
        matches = search_in_file(
            log_file,
            args.pattern,
            case_sensitive=not args.ignore_case,
            use_regex=args.regex,
            max_lines=args.max_lines
        )
        
        if matches:
            all_matches.append((log_file, matches))
    
    # Display results
    display_matches(
        all_matches,
        show_line_numbers=not args.no_line_numbers
    )
    
    # Return appropriate exit code
    sys.exit(0 if all_matches else 1)


if __name__ == "__main__":
    main()
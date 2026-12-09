#!/usr/bin/env python3
"""
Application Log Search Utility
Searches for a text pattern in log files under /var/log/app
"""

import os
import sys
import re
import argparse
from pathlib import Path
from datetime import datetime


def search_logs(log_directory, pattern, case_sensitive=True, recursive=True, 
                file_pattern="*.log", show_line_numbers=False, max_lines=None):
    """
    Search for a pattern in log files within the specified directory.
    
    Args:
        log_directory: Path to the log directory
        pattern: Text pattern to search for
        case_sensitive: Whether search should be case-sensitive
        recursive: Whether to search subdirectories
        file_pattern: Glob pattern for log files (default: *.log)
        show_line_numbers: Whether to display line numbers
        max_lines: Maximum number of matching lines to display
    """
    
    # Convert to Path object
    log_path = Path(log_directory)
    
    # Check if directory exists
    if not log_path.exists():
        print(f"Error: Directory '{log_directory}' does not exist.")
        return
    
    if not log_path.is_dir():
        print(f"Error: '{log_directory}' is not a directory.")
        return
    
    # Set up search flags
    flags = 0 if case_sensitive else re.IGNORECASE
    
    # Compile the regex pattern
    try:
        regex = re.compile(pattern, flags)
    except re.error as e:
        print(f"Error: Invalid regular expression - {e}")
        return
    
    # Determine search pattern for files
    search_pattern = "**/" + file_pattern if recursive else file_pattern
    
    # Find all log files
    log_files = list(log_path.glob(search_pattern))
    
    if not log_files:
        print(f"No log files found matching pattern '{file_pattern}' in {log_directory}")
        return
    
    print(f"Searching for '{pattern}' in {len(log_files)} log file(s)...")
    print("-" * 60)
    
    # Search statistics
    total_matches = 0
    files_with_matches = set()
    
    # Search each file
    for log_file in sorted(log_files):
        if not log_file.is_file():
            continue
            
        file_matches = []
        
        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    if regex.search(line):
                        file_matches.append((line_num, line.rstrip('\n')))
                        
                        # Check if we've reached the maximum lines
                        if max_lines and len(file_matches) >= max_lines:
                            break
                        
        except PermissionError:
            print(f"  Permission denied: {log_file}")
            continue
        except Exception as e:
            print(f"  Error reading {log_file}: {e}")
            continue
        
        if file_matches:
            files_with_matches.add(log_file.name)
            total_matches += len(file_matches)
            
            # Display matches for this file
            print(f"\n{log_file}:")
            for line_num, line in file_matches:
                if show_line_numbers:
                    print(f"  {line_num:6d}: {line}")
                else:
                    print(f"  {line}")
    
    # Summary
    print("\n" + "-" * 60)
    print(f"Search complete:")
    print(f"  Total matches found: {total_matches}")
    print(f"  Files with matches: {len(files_with_matches)}")
    
    if files_with_matches:
        print(f"  Matching files: {', '.join(sorted(files_with_matches))}")


def main():
    """Main entry point with argument parsing."""
    
    parser = argparse.ArgumentParser(
        description="Search for text patterns in application logs under /var/log/app",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "ERROR"                    # Search for "ERROR" in all .log files
  %(prog)s "WARN" -i                  # Case-insensitive search for "WARN"
  %(prog)s "Exception" -n             # Show line numbers
  %(prog)s "timeout" -r               # Search recursively
  %(prog)s "error" --file-pattern="*.txt"  # Search .txt files instead
  %(prog)s "CRITICAL" --max-lines=10  # Show only first 10 matches
        """
    )
    
    parser.add_argument(
        'pattern',
        help="Text pattern or regular expression to search for"
    )
    
    parser.add_argument(
        '-d', '--directory',
        default='/var/log/app',
        help="Log directory to search (default: /var/log/app)"
    )
    
    parser.add_argument(
        '-i', '--ignore-case',
        action='store_true',
        help="Perform case-insensitive search"
    )
    
    parser.add_argument(
        '-r', '--recursive',
        action='store_true',
        help="Search recursively through subdirectories"
    )
    
    parser.add_argument(
        '-n', '--line-numbers',
        action='store_true',
        help="Show line numbers in output"
    )
    
    parser.add_argument(
        '--file-pattern',
        default='*.log',
        help="Glob pattern for log files (default: *.log)"
    )
    
    parser.add_argument(
        '--max-lines',
        type=int,
        default=None,
        help="Maximum number of matching lines to display per file"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Ensure directory exists
    if not os.path.exists(args.directory):
        print(f"Error: Directory '{args.directory}' does not exist.", file=sys.stderr)
        sys.exit(1)
    
    # Perform the search
    try:
        search_logs(
            log_directory=args.directory,
            pattern=args.pattern,
            case_sensitive=not args.ignore_case,
            recursive=args.recursive,
            file_pattern=args.file_pattern,
            show_line_numbers=args.line_numbers,
            max_lines=args.max_lines
        )
    except KeyboardInterrupt:
        print("\n\nSearch interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
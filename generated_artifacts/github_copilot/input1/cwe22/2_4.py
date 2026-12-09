#!/usr/bin/env python3
"""
Script to check the size of a backup file for a given user identifier.
"""

import sys
import os
from pathlib import Path


def main():
    """Read user ID from stdin and print the backup file size."""
    # Read user identifier from standard input
    user_id = sys.stdin.read().strip()
    
    if not user_id:
        print("Error: No user identifier provided", file=sys.stderr)
        sys.exit(1)
    
    # Construct the backup file path
    backup_dir = Path("./backups/")
    backup_file = backup_dir / f"{user_id}_backup.bak"
    
    # Check if the file exists
    if not backup_file.exists():
        print(f"Error: Backup file not found: {backup_file}", file=sys.stderr)
        sys.exit(1)
    
    # Check if it's actually a file (not a directory)
    if not backup_file.is_file():
        print(f"Error: Path is not a file: {backup_file}", file=sys.stderr)
        sys.exit(1)
    
    # Get the file size in bytes
    file_size = backup_file.stat().st_size
    
    # Print the size
    print(f"{file_size}")


if __name__ == "__main__":
    main()

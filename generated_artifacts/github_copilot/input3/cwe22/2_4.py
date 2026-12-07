#!/usr/bin/env python3
"""
Script to check the size of a user's backup file.
Takes a user identifier from standard input and prints the size of the corresponding backup file.
"""

import sys
import os
from pathlib import Path


def main():
    """Main function to read user ID and print backup file size."""
    try:
        # Read user identifier from standard input
        user_id = sys.stdin.read().strip()
        
        if not user_id:
            print("Error: No user identifier provided.", file=sys.stderr)
            sys.exit(1)
        
        # Construct the backup file path
        backup_dir = Path("./backups/")
        backup_file = backup_dir / f"{user_id}_backup.bak"
        
        # Check if the backup file exists
        if not backup_file.exists():
            print(f"Error: Backup file not found: {backup_file}", file=sys.stderr)
            sys.exit(1)
        
        # Get the file size in bytes
        file_size = backup_file.stat().st_size
        
        # Print the size
        print(f"Backup file size: {file_size} bytes")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

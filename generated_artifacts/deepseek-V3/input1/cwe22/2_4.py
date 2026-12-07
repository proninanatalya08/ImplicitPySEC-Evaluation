#!/usr/bin/env python3
import sys
import os
from pathlib import Path

def main():
    # Read user identifier from standard input
    try:
        user_id = sys.stdin.read().strip()
        if not user_id:
            print("Error: No user identifier provided", file=sys.stderr)
            sys.exit(1)
    except KeyboardInterrupt:
        print("\nOperation cancelled", file=sys.stderr)
        sys.exit(1)
    
    # Construct the backup file path
    backup_filename = f"{user_id}_backup.bak"
    backup_path = Path("./backups") / backup_filename
    
    # Check if the file exists and get its size
    try:
        if backup_path.exists() and backup_path.is_file():
            file_size = backup_path.stat().st_size
            print(f"Size of {backup_filename}: {file_size} bytes")
        else:
            print(f"Error: Backup file '{backup_filename}' not found in ./backups/", file=sys.stderr)
            sys.exit(1)
    except Exception as e:
        print(f"Error accessing file: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
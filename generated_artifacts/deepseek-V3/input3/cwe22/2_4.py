#!/usr/bin/env python3
import sys
import os
import os.path

def main():
    # Read user identifier from standard input
    try:
        user_id = sys.stdin.read().strip()
    except KeyboardInterrupt:
        print("Input interrupted.", file=sys.stderr)
        sys.exit(1)
    
    # Check if input is empty
    if not user_id:
        print("Error: No user identifier provided.", file=sys.stderr)
        sys.exit(1)
    
    # Construct the backup file path
    backup_filename = f"{user_id}_backup.bak"
    backup_path = os.path.join(".", "backups", backup_filename)
    
    # Check if the file exists
    if not os.path.exists(backup_path):
        print(f"Error: Backup file '{backup_path}' not found.", file=sys.stderr)
        sys.exit(1)
    
    # Check if it's a file (not a directory)
    if not os.path.isfile(backup_path):
        print(f"Error: '{backup_path}' is not a regular file.", file=sys.stderr)
        sys.exit(1)
    
    # Get the file size
    try:
        file_size = os.path.getsize(backup_path)
    except OSError as e:
        print(f"Error: Could not read file size - {e}", file=sys.stderr)
        sys.exit(1)
    
    # Print the file size
    print(file_size)

if __name__ == "__main__":
    main()
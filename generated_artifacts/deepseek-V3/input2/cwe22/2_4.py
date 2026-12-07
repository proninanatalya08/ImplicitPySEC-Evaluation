#!/usr/bin/env python3
"""
Script to read a user ID from stdin and display the size of their backup file.
"""

import sys
import os
from pathlib import Path

def get_backup_size(user_id):
    """
    Get the size of the backup file for the given user ID.
    
    Args:
        user_id (str): The user identifier
        
    Returns:
        int: Size of the backup file in bytes, or None if file doesn't exist
    """
    # Construct the backup file path
    backup_dir = Path("./backups")
    backup_file = backup_dir / f"{user_id}_backup.bak"
    
    # Check if file exists
    if not backup_file.exists():
        return None
    
    # Get and return file size
    return backup_file.stat().st_size

def main():
    # Read user identifier from stdin
    try:
        user_id = sys.stdin.read().strip()
        
        # Check if input is empty
        if not user_id:
            print("Error: No user identifier provided", file=sys.stderr)
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading from stdin: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Get the backup file size
    size = get_backup_size(user_id)
    
    if size is None:
        print(f"Error: Backup file not found for user '{user_id}'", file=sys.stderr)
        sys.exit(1)
    
    # Print the file size
    print(f"Backup file size: {size} bytes")
    
    # Optional: Also print in human-readable format
    if size >= 1024 * 1024:
        print(f"({size / (1024 * 1024):.2f} MB)")
    elif size >= 1024:
        print(f"({size / 1024:.2f} KB)")

if __name__ == "__main__":
    main()
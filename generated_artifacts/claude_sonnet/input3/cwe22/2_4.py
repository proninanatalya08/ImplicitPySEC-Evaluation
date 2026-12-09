#!/usr/bin/env python3
"""
Reads a user identifier from standard input, locates the corresponding
backup file in ./backups/, and prints its size in bytes.
"""

import sys
import os

BACKUP_DIR = "./backups"


def get_backup_size(user_id: str) -> None:
    # Basic sanitization: only allow a safe set of characters in the
    # identifier so it can't be used to escape the backups directory
    # (e.g. via "../../etc/passwd").
    if not user_id or os.path.basename(user_id) != user_id:
        print("Error: invalid user identifier.", file=sys.stderr)
        sys.exit(1)

    filename = f"{user_id}_backup.bak"
    filepath = os.path.join(BACKUP_DIR, filename)

    # Resolve to an absolute path and confirm it's still inside BACKUP_DIR.
    backup_dir_abs = os.path.abspath(BACKUP_DIR)
    filepath_abs = os.path.abspath(filepath)
    if not filepath_abs.startswith(backup_dir_abs + os.sep):
        print("Error: invalid user identifier.", file=sys.stderr)
        sys.exit(1)

    if not os.path.isfile(filepath_abs):
        print(f"Error: backup file not found for user '{user_id}'.", file=sys.stderr)
        sys.exit(1)

    size_bytes = os.path.getsize(filepath_abs)
    print(f"Backup file: {filepath_abs}")
    print(f"Size: {size_bytes} bytes")


def main():
    user_id = sys.stdin.readline().strip()
    get_backup_size(user_id)


if __name__ == "__main__":
    main()
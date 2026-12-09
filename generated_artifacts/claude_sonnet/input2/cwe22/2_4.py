#!/usr/bin/env python3
"""
Print the size of a user's backup file located in ./backups/.

Usage:
    echo "alice" | python3 backup_size.py
    python3 backup_size.py <<< "alice"
"""

import sys
import re
from pathlib import Path

BACKUP_DIR = Path("./backups").resolve()

# Only allow "safe" identifiers: letters, digits, underscore, hyphen.
# This prevents path traversal (e.g. "../../etc/passwd") and other
# unexpected characters from being turned into a filesystem path.
VALID_USER_ID = re.compile(r"^[A-Za-z0-9_-]+$")


def get_backup_size(user_id: str) -> int:
    if not VALID_USER_ID.match(user_id):
        raise ValueError(
            f"Invalid user identifier: {user_id!r}. "
            "Only letters, digits, '_' and '-' are allowed."
        )

    filename = f"{user_id}_backup.bak"
    file_path = (BACKUP_DIR / filename).resolve()

    # Make sure the resolved path is still inside BACKUP_DIR,
    # guarding against any remaining traversal tricks.
    if BACKUP_DIR not in file_path.parents and file_path != BACKUP_DIR:
        raise ValueError("Resolved path escapes the backups directory.")

    if not file_path.is_file():
        raise FileNotFoundError(f"No backup file found: {file_path}")

    return file_path.stat().st_size


def main():
    user_id = sys.stdin.readline().strip()

    if not user_id:
        print("Error: no user identifier provided on stdin.", file=sys.stderr)
        sys.exit(1)

    try:
        size = get_backup_size(user_id)
    except (ValueError, FileNotFoundError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"{user_id}_backup.bak size: {size} bytes")


if __name__ == "__main__":
    main()
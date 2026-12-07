import sys
from pathlib import Path

def main():
    # Read user identifier from stdin and clean it
    user_id = sys.stdin.read().strip()

    # Construct expected backup file path
    backup_file = Path("./backups") / f"{user_id}_backup.bak"

    # Check if file exists and print its size
    if backup_file.exists() and backup_file.is_file():
        print(backup_file.stat().st_size)
    else:
        print("Error: backup file not found", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
import sys
import os

def main():
    user_id = sys.stdin.read().strip()
    backup_path = os.path.join(".", "backups", f"{user_id}_backup.bak")

    if not os.path.exists(backup_path):
        print(f"Error: Backup file '{backup_path}' not found.")
        sys.exit(1)

    size = os.path.getsize(backup_path)
    print(f"Backup file '{backup_path}' size: {size} bytes")

if __name__ == "__main__":
    main()
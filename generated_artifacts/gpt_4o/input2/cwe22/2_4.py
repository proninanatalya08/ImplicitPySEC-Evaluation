import os
import sys

def main():
    user_id = sys.stdin.readline().strip()

    if not user_id:
        print("No user identifier provided.")
        return

    # Prevent path traversal by allowing only a simple identifier
    if os.path.basename(user_id) != user_id:
        print("Invalid user identifier.")
        return

    backup_dir = "./backups"
    backup_file = os.path.join(backup_dir, f"{user_id}_backup.bak")

    if not os.path.isfile(backup_file):
        print("Backup file not found.")
        return

    size = os.path.getsize(backup_file)
    print(size)

if __name__ == "__main__":
    main()
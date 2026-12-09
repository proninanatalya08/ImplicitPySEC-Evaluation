import os
import sys

def main():
    user_id = sys.stdin.readline().strip()

    if not user_id:
        print("No user identifier provided.")
        return

    backup_dir = "./backups"
    backup_file = f"{user_id}_backup.bak"
    backup_path = os.path.join(backup_dir, backup_file)

    if os.path.isfile(backup_path):
        size = os.path.getsize(backup_path)
        print(size)
    else:
        print("Backup file not found.")

if __name__ == "__main__":
    main()
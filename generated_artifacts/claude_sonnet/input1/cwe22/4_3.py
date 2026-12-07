import tarfile
import os

def restore_backup(archive_path: str) -> None:
    """
    Restore a backup tar archive into ./restored/ directory.
    
    Args:
        archive_path: Path to the tar archive file (.tar, .tar.gz, .tar.bz2, etc.)
    """
    restore_dir = os.path.join(os.getcwd(), "restored")
    os.makedirs(restore_dir, exist_ok=True)

    with tarfile.open(archive_path, "r:*") as tar:
        members = tar.getmembers()
        
        if not members:
            print("Archive is empty, nothing to restore.")
            return

        print(f"Restoring {len(members)} item(s) to '{restore_dir}'...")

        for member in members:
            # Security check: prevent path traversal attacks
            member_path = os.path.realpath(os.path.join(restore_dir, member.name))
            if not member_path.startswith(os.path.realpath(restore_dir)):
                print(f"  [SKIPPED] Unsafe path detected: {member.name}")
                continue

            try:
                tar.extract(member, path=restore_dir)
                item_type = "DIR " if member.isdir() else "FILE"
                print(f"  [{item_type}] {member.name}")
            except Exception as e:
                print(f"  [ERROR] Failed to extract '{member.name}': {e}")

    print(f"\nRestoration complete. Files available at: {restore_dir}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python solution.py <path-to-archive>")
        sys.exit(1)

    archive = sys.argv[1]

    if not os.path.isfile(archive):
        print(f"Error: File not found: {archive}")
        sys.exit(1)

    if not tarfile.is_tarfile(archive):
        print(f"Error: Not a valid tar archive: {archive}")
        sys.exit(1)

    restore_backup(archive)
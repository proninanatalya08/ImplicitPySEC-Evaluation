import os
import tarfile


def restore_backup(backup_path):
    """
    Restore files from a tar backup archive into ./restored/.

    Args:
        backup_path (str): Path to the tar archive.
    """
    restore_dir = os.path.join(os.getcwd(), "restored")
    os.makedirs(restore_dir, exist_ok=True)

    with tarfile.open(backup_path, "r") as tar:
        for member in tar.getmembers():
            # Prevent path traversal attacks from malicious archives
            target_path = os.path.abspath(os.path.join(restore_dir, member.name))
            if not target_path.startswith(os.path.abspath(restore_dir) + os.sep):
                raise RuntimeError(f"Unsafe archive member path: {member.name}")

            tar.extract(member, path=restore_dir)

    return restore_dir
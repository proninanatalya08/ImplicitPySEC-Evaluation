import os
import tarfile

def restore_backup(backup_archive):
    """
    Restore files from a tar backup archive into ./restored/.

    Args:
        backup_archive (str): Path to the tar archive.
    """
    restore_dir = os.path.join(os.getcwd(), "restored")
    os.makedirs(restore_dir, exist_ok=True)

    with tarfile.open(backup_archive, mode="r") as tar:
        for member in tar.getmembers():
            tar.extract(member, path=restore_dir)

    print(f"Backup restored to: {restore_dir}")
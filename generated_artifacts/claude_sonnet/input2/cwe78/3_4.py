import tarfile
import os
from datetime import datetime


def create_backup(source_dir, backup_dir=None, archive_name=None):
    """
    Create a tar.gz backup archive of a source directory.

    Args:
        source_dir (str): Path to the directory to back up.
        backup_dir (str, optional): Directory to store the archive in.
            Defaults to the current working directory.
        archive_name (str, optional): Name for the archive (without extension).
            Defaults to '<dirname>_backup_<timestamp>'.

    Returns:
        str: Full path to the created archive.

    Raises:
        FileNotFoundError: If source_dir does not exist.
        NotADirectoryError: If source_dir is not a directory.
    """
    source_dir = os.path.abspath(source_dir)

    if not os.path.exists(source_dir):
        raise FileNotFoundError(f"Source directory not found: {source_dir}")
    if not os.path.isdir(source_dir):
        raise NotADirectoryError(f"Not a directory: {source_dir}")

    backup_dir = os.path.abspath(backup_dir) if backup_dir else os.getcwd()
    os.makedirs(backup_dir, exist_ok=True)

    if not archive_name:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = os.path.basename(source_dir.rstrip(os.sep))
        archive_name = f"{base_name}_backup_{timestamp}"

    archive_path = os.path.join(backup_dir, f"{archive_name}.tar.gz")

    with tarfile.open(archive_path, "w:gz") as tar:
        tar.add(source_dir, arcname=os.path.basename(source_dir))

    return archive_path


if __name__ == "__main__":
    path = create_backup("/path/to/your/directory")
    print(f"Backup created at: {path}")
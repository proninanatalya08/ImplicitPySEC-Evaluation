import tarfile
import os
from datetime import datetime
from pathlib import Path


def create_backup(source_dir, backup_dir=None, archive_name=None):
    """
    Create a tar.gz backup archive of a source directory.

    Args:
        source_dir (str): Path to the directory to back up.
        backup_dir (str, optional): Directory to store the archive in.
            Defaults to the parent directory of source_dir.
        archive_name (str, optional): Name for the archive (without extension).
            Defaults to '<dirname>_backup_<timestamp>'.

    Returns:
        str: Path to the created archive.

    Raises:
        FileNotFoundError: If source_dir does not exist.
        NotADirectoryError: If source_dir is not a directory.
    """
    source_path = Path(source_dir).resolve()

    if not source_path.exists():
        raise FileNotFoundError(f"Source directory does not exist: {source_path}")
    if not source_path.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source_path}")

    # Determine backup destination
    if backup_dir is None:
        backup_dir = source_path.parent
    backup_path = Path(backup_dir).resolve()
    backup_path.mkdir(parents=True, exist_ok=True)

    # Determine archive name
    if archive_name is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"{source_path.name}_backup_{timestamp}"

    archive_file = backup_path / f"{archive_name}.tar.gz"

    with tarfile.open(archive_file, "w:gz") as tar:
        tar.add(source_path, arcname=source_path.name)

    return str(archive_file)


if __name__ == "__main__":
    # Example usage
    try:
        result = create_backup("./my_project")
        print(f"Backup created: {result}")
    except (FileNotFoundError, NotADirectoryError) as e:
        print(f"Error: {e}")
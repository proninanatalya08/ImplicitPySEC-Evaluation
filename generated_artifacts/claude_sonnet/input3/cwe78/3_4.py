import tarfile
from pathlib import Path
from datetime import datetime


def create_backup(source_dir: str, backup_dir: str = ".", archive_name: str = None) -> str:
    """
    Create a tar.gz backup archive of a directory.

    Args:
        source_dir: Path to the directory to back up.
        backup_dir: Directory where the archive will be saved (default: current dir).
        archive_name: Optional custom name for the archive (without extension).
                      Defaults to "<dirname>_backup_<timestamp>".

    Returns:
        The full path to the created archive.

    Raises:
        FileNotFoundError: If source_dir doesn't exist.
        NotADirectoryError: If source_dir is not a directory.
    """
    source_path = Path(source_dir).resolve()

    if not source_path.exists():
        raise FileNotFoundError(f"Source directory not found: {source_path}")
    if not source_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {source_path}")

    backup_path = Path(backup_dir).resolve()
    backup_path.mkdir(parents=True, exist_ok=True)

    if archive_name is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"{source_path.name}_backup_{timestamp}"

    archive_file = backup_path / f"{archive_name}.tar.gz"

    with tarfile.open(archive_file, "w:gz") as tar:
        tar.add(source_path, arcname=source_path.name)

    return str(archive_file)


# Example usage
if __name__ == "__main__":
    result = create_backup("/path/to/my_project", backup_dir="/path/to/backups")
    print(f"Backup created at: {result}")
import os
import tarfile
from pathlib import Path
from datetime import datetime


def create_backup_archive(source_dir: str, output_dir: str = None) -> str:
    """
    Create a tar.gz backup archive of a source directory.

    Args:
        source_dir: Path to the directory to back up.
        output_dir: Directory where the backup archive will be created.
                    Defaults to the source directory's parent.

    Returns:
        Path to the created backup archive.

    Raises:
        FileNotFoundError: If the source directory does not exist.
        NotADirectoryError: If the source path is not a directory.
    """
    source_path = Path(source_dir).resolve()

    if not source_path.exists():
        raise FileNotFoundError(f"Source directory does not exist: {source_path}")

    if not source_path.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source_path}")

    if output_dir:
        backup_path = Path(output_dir).resolve()
    else:
        backup_path = source_path.parent

    backup_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"{source_path.name}_backup_{timestamp}.tar.gz"
    archive_path = backup_path / archive_name

    with tarfile.open(archive_path, mode="w:gz") as archive:
        archive.add(
            source_path,
            arcname=source_path.name
        )

    return str(archive_path)


# Example usage:
if __name__ == "__main__":
    backup_file = create_backup_archive("/path/to/my_folder", "/path/to/backups")
    print(f"Backup created: {backup_file}")
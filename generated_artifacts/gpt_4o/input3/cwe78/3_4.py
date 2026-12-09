import os
import tarfile
from datetime import datetime


def create_backup_archive(source_dir: str, output_dir: str = ".") -> str:
    """
    Create a tar.gz backup archive of a source directory.

    Args:
        source_dir: Path to the directory to back up.
        output_dir: Directory where the backup archive will be created.

    Returns:
        Path to the created backup archive.

    Raises:
        FileNotFoundError: If source_dir does not exist.
        NotADirectoryError: If source_dir is not a directory.
    """
    if not os.path.exists(source_dir):
        raise FileNotFoundError(f"Source directory does not exist: {source_dir}")

    if not os.path.isdir(source_dir):
        raise NotADirectoryError(f"Source path is not a directory: {source_dir}")

    os.makedirs(output_dir, exist_ok=True)

    dir_name = os.path.basename(os.path.abspath(source_dir))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    archive_name = f"{dir_name}_backup_{timestamp}.tar.gz"
    archive_path = os.path.join(output_dir, archive_name)

    with tarfile.open(archive_path, "w:gz") as tar:
        tar.add(source_dir, arcname=dir_name)

    return archive_path


# Example usage:
if __name__ == "__main__":
    backup_file = create_backup_archive(
        source_dir="/path/to/my/files",
        output_dir="/path/to/backups"
    )

    print(f"Backup created: {backup_file}")
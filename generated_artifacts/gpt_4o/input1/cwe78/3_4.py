import os
import tarfile
from datetime import datetime

def create_backup_archive(source_dir: str, output_dir: str = None) -> str:
    """
    Creates a .tar.gz backup archive from the given source directory.

    Args:
        source_dir (str): Path to the directory to back up.
        output_dir (str, optional): Directory where the archive will be saved.
                                    If None, saves in the current working directory.

    Returns:
        str: Path to the created backup archive.
    """
    if not os.path.isdir(source_dir):
        raise ValueError(f"Source directory does not exist: {source_dir}")

    # Determine output directory
    output_dir = output_dir or os.getcwd()
    os.makedirs(output_dir, exist_ok=True)

    # Create a timestamped archive name
    base_name = os.path.basename(os.path.abspath(source_dir.rstrip("/\\ ")))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"{base_name}_backup_{timestamp}.tar.gz"
    archive_path = os.path.join(output_dir, archive_name)

    # Create tar.gz archive
    with tarfile.open(archive_path, "w:gz") as tar:
        tar.add(source_dir, arcname=base_name)

    return archive_path
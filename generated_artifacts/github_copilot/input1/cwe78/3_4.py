"""
File manager backup utility for creating tar.gz archives.
"""

import os
import tarfile
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple


def create_backup_archive(
    source_dir: str,
    output_dir: Optional[str] = None,
    archive_name: Optional[str] = None,
    compression: str = "gz"
) -> Tuple[bool, str]:
    """
    Create a compressed tar archive backup of a source directory.
    
    Args:
        source_dir (str): Path to the source directory to backup.
        output_dir (str, optional): Directory where the archive will be saved.
                                    Defaults to current working directory.
        archive_name (str, optional): Name of the archive file (without extension).
                                      Defaults to 'backup_<timestamp>'.
        compression (str): Compression type ('gz', 'bz2', 'xz'). Defaults to 'gz'.
    
    Returns:
        Tuple[bool, str]: (success: bool, message: str)
                         - success: True if backup was created successfully
                         - message: Path to created archive or error message
    """
    
    source_path = Path(source_dir).resolve()
    
    if not source_path.exists():
        return False, f"Source directory does not exist: {source_dir}"
    
    if not source_path.is_dir():
        return False, f"Source path is not a directory: {source_dir}"
    
    if output_dir is None:
        output_dir = os.getcwd()
    
    output_path = Path(output_dir).resolve()
    
    try:
        output_path.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        return False, f"Failed to create output directory: {str(e)}"
    
    if archive_name is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"backup_{timestamp}"
    
    if compression not in {"gz", "bz2", "xz", ""}:
        return False, f"Invalid compression type: {compression}"
    
    if compression:
        archive_filename = f"{archive_name}.tar.{compression}"
    else:
        archive_filename = f"{archive_name}.tar"
    
    archive_full_path = output_path / archive_filename
    
    if archive_full_path.exists():
        return False, f"Archive already exists: {archive_full_path}"
    
    try:
        with tarfile.open(archive_full_path, f"w:{compression}") as tar:
            tar.add(source_path, arcname=source_path.name, recursive=True)
        
        archive_size = archive_full_path.stat().st_size
        size_mb = archive_size / (1024 * 1024)
        
        return True, f"Backup created: {archive_full_path} ({size_mb:.2f} MB)"
    
    except (OSError, tarfile.TarError) as e:
        if archive_full_path.exists():
            try:
                archive_full_path.unlink()
            except OSError:
                pass
        return False, f"Failed to create backup archive: {str(e)}"
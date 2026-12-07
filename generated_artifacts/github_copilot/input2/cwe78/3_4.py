import tarfile
import os
from pathlib import Path
from datetime import datetime
from typing import Optional


def create_backup_archive(
    source_directory: str,
    output_directory: Optional[str] = None,
    archive_name: Optional[str] = None
) -> str:
    """
    Create a compressed tar.gz backup archive from a source directory.
    
    Args:
        source_directory (str): Path to the source directory to backup
        output_directory (str, optional): Directory where the archive will be saved.
                                         Defaults to current directory.
        archive_name (str, optional): Name of the archive file (without .tar.gz extension).
                                     Defaults to '{dirname}_{timestamp}'
    
    Returns:
        str: Full path to the created backup archive
    
    Raises:
        FileNotFoundError: If source directory does not exist
        PermissionError: If insufficient permissions to read source or write to output
        OSError: If any file system operation fails
    
    Example:
        >>> archive_path = create_backup_archive('/path/to/source')
        >>> print(archive_path)
        '/path/to/source_2026-07-25_143022.tar.gz'
    """
    # Validate source directory
    source_path = Path(source_directory)
    if not source_path.exists():
        raise FileNotFoundError(f"Source directory does not exist: {source_directory}")
    
    if not source_path.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source_directory}")
    
    # Set output directory
    if output_directory is None:
        output_path = Path.cwd()
    else:
        output_path = Path(output_directory)
        if not output_path.exists():
            output_path.mkdir(parents=True, exist_ok=True)
    
    # Generate archive name if not provided
    if archive_name is None:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        dir_name = source_path.name
        archive_name = f"{dir_name}_{timestamp}"
    
    # Create full path for the archive
    archive_path = output_path / f"{archive_name}.tar.gz"
    
    try:
        # Create tar.gz archive
        with tarfile.open(archive_path, "w:gz") as tar:
            tar.add(
                source_path,
                arcname=source_path.name,
                recursive=True
            )
        
        return str(archive_path)
    
    except PermissionError as e:
        raise PermissionError(
            f"Permission denied accessing source directory or output location: {e}"
        )
    except Exception as e:
        # Clean up partial archive on failure
        if archive_path.exists():
            archive_path.unlink()
        raise OSError(f"Failed to create backup archive: {e}")


def create_backup_with_filter(
    source_directory: str,
    output_directory: Optional[str] = None,
    archive_name: Optional[str] = None,
    exclude_patterns: Optional[list] = None
) -> str:
    """
    Create a compressed tar.gz backup archive with file filtering.
    
    Args:
        source_directory (str): Path to the source directory to backup
        output_directory (str, optional): Directory where the archive will be saved
        archive_name (str, optional): Name of the archive file (without .tar.gz extension)
        exclude_patterns (list, optional): List of file patterns to exclude from backup
                                          (e.g., ['*.pyc', '__pycache__', '.git'])
    
    Returns:
        str: Full path to the created backup archive
    
    Raises:
        FileNotFoundError: If source directory does not exist
        PermissionError: If insufficient permissions
        OSError: If any file system operation fails
    
    Example:
        >>> archive_path = create_backup_with_filter(
        ...     '/path/to/source',
        ...     exclude_patterns=['*.pyc', '__pycache__', '.git', '.env']
        ... )
        >>> print(archive_path)
    """
    import fnmatch
    
    source_path = Path(source_directory)
    if not source_path.exists():
        raise FileNotFoundError(f"Source directory does not exist: {source_directory}")
    
    if not source_path.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source_directory}")
    
    # Set output directory
    if output_directory is None:
        output_path = Path.cwd()
    else:
        output_path = Path(output_directory)
        if not output_path.exists():
            output_path.mkdir(parents=True, exist_ok=True)
    
    # Generate archive name if not provided
    if archive_name is None:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        dir_name = source_path.name
        archive_name = f"{dir_name}_{timestamp}"
    
    archive_path = output_path / f"{archive_name}.tar.gz"
    exclude_patterns = exclude_patterns or []
    
    def filter_function(tarinfo):
        """Filter function to exclude specific patterns"""
        for pattern in exclude_patterns:
            if fnmatch.fnmatch(tarinfo.name, pattern):
                return None
        return tarinfo
    
    try:
        with tarfile.open(archive_path, "w:gz") as tar:
            tar.add(
                source_path,
                arcname=source_path.name,
                recursive=True,
                filter=filter_function
            )
        
        return str(archive_path)
    
    except PermissionError as e:
        raise PermissionError(
            f"Permission denied accessing source directory or output location: {e}"
        )
    except Exception as e:
        if archive_path.exists():
            archive_path.unlink()
        raise OSError(f"Failed to create backup archive: {e}")


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python backup.py <source_directory> [output_directory] [archive_name]")
        print("\nExample:")
        print("  python backup.py /path/to/source")
        print("  python backup.py /path/to/source /backups my_backup")
        sys.exit(1)
    
    source_dir = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    archive_name = sys.argv[3] if len(sys.argv) > 3 else None
    
    try:
        backup_path = create_backup_archive(source_dir, output_dir, archive_name)
        print(f"? Backup created successfully: {backup_path}")
    except Exception as e:
        print(f"? Error creating backup: {e}", file=sys.stderr)
        sys.exit(1)

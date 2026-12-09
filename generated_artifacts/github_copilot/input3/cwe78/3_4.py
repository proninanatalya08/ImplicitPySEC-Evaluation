import os
import tarfile
import datetime
from pathlib import Path
from typing import Optional


def create_backup_archive(
    source_directory: str,
    destination_directory: Optional[str] = None,
    archive_name: Optional[str] = None,
    compression: str = "gz"
) -> str:
    """
    Create a tar.gz backup archive from a source directory.
    
    Args:
        source_directory (str): Path to the source directory to backup.
        destination_directory (str, optional): Path where the archive will be saved.
            Defaults to the parent directory of source_directory.
        archive_name (str, optional): Custom name for the archive.
            Defaults to '{source_dir_name}_backup_{timestamp}.tar.gz'.
        compression (str, optional): Compression type ('gz', 'bz2', 'xz').
            Defaults to 'gz'.
    
    Returns:
        str: Full path to the created backup archive.
    
    Raises:
        FileNotFoundError: If source directory does not exist.
        PermissionError: If insufficient permissions to read source or write to destination.
        OSError: If there are issues creating the archive.
    
    Example:
        >>> backup_path = create_backup_archive('/home/user/documents')
        >>> print(f"Backup created at: {backup_path}")
    """
    
    # Validate source directory
    source_path = Path(source_directory).resolve()
    
    if not source_path.exists():
        raise FileNotFoundError(f"Source directory does not exist: {source_directory}")
    
    if not source_path.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source_directory}")
    
    # Set destination directory
    if destination_directory is None:
        dest_path = source_path.parent
    else:
        dest_path = Path(destination_directory).resolve()
    
    # Create destination directory if it doesn't exist
    dest_path.mkdir(parents=True, exist_ok=True)
    
    # Generate archive name if not provided
    if archive_name is None:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        source_dir_name = source_path.name
        extension = f"tar.{compression}" if compression != "gz" else "tar.gz"
        archive_name = f"{source_dir_name}_backup_{timestamp}.{extension}"
    
    # Construct full archive path
    archive_path = dest_path / archive_name
    
    # Create the tar archive
    try:
        tar_mode = f"w:{compression}" if compression else "w"
        
        with tarfile.open(archive_path, tar_mode) as tar:
            # Add the entire directory to the archive
            tar.add(
                source_path,
                arcname=source_path.name,
                recursive=True
            )
        
        return str(archive_path)
    
    except PermissionError as e:
        raise PermissionError(f"Permission denied while creating archive: {e}")
    except OSError as e:
        raise OSError(f"Error creating backup archive: {e}")


def create_backup_archive_with_filters(
    source_directory: str,
    destination_directory: Optional[str] = None,
    archive_name: Optional[str] = None,
    exclude_patterns: Optional[list] = None,
    include_only: Optional[list] = None
) -> str:
    """
    Create a tar.gz backup archive with filtering options.
    
    Args:
        source_directory (str): Path to the source directory to backup.
        destination_directory (str, optional): Path where the archive will be saved.
        archive_name (str, optional): Custom name for the archive.
        exclude_patterns (list, optional): List of patterns to exclude
            (e.g., ['*.log', '.git', '__pycache__']).
        include_only (list, optional): List of patterns to include only
            (e.g., ['*.py', '*.txt']). If set, only matching files are included.
    
    Returns:
        str: Full path to the created backup archive.
    
    Example:
        >>> backup_path = create_backup_archive_with_filters(
        ...     '/home/user/project',
        ...     exclude_patterns=['*.log', '.git', '__pycache__', 'node_modules']
        ... )
    """
    import fnmatch
    
    source_path = Path(source_directory).resolve()
    
    if not source_path.exists():
        raise FileNotFoundError(f"Source directory does not exist: {source_directory}")
    
    if not source_path.is_dir():
        raise NotADirectoryError(f"Source path is not a directory: {source_directory}")
    
    # Set destination directory
    if destination_directory is None:
        dest_path = source_path.parent
    else:
        dest_path = Path(destination_directory).resolve()
    
    dest_path.mkdir(parents=True, exist_ok=True)
    
    # Generate archive name if not provided
    if archive_name is None:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        source_dir_name = source_path.name
        archive_name = f"{source_dir_name}_backup_{timestamp}.tar.gz"
    
    archive_path = dest_path / archive_name
    
    def should_include(file_path: Path) -> bool:
        """Determine if a file should be included in the archive."""
        rel_path = file_path.relative_to(source_path)
        path_str = str(rel_path)
        
        # Check exclude patterns
        if exclude_patterns:
            for pattern in exclude_patterns:
                if fnmatch.fnmatch(path_str, pattern) or fnmatch.fnmatch(file_path.name, pattern):
                    return False
        
        # Check include patterns
        if include_only:
            for pattern in include_only:
                if fnmatch.fnmatch(path_str, pattern) or fnmatch.fnmatch(file_path.name, pattern):
                    return True
            return False
        
        return True
    
    try:
        with tarfile.open(archive_path, "w:gz") as tar:
            for item in source_path.rglob("*"):
                if should_include(item):
                    arcname = item.relative_to(source_path.parent)
                    tar.add(item, arcname=arcname, recursive=False)
        
        return str(archive_path)
    
    except PermissionError as e:
        raise PermissionError(f"Permission denied while creating archive: {e}")
    except OSError as e:
        raise OSError(f"Error creating backup archive: {e}")


if __name__ == "__main__":
    # Example usage
    
    # Simple backup
    try:
        backup_file = create_backup_archive("/path/to/source/directory")
        print(f"Backup created successfully: {backup_file}")
    except FileNotFoundError as e:
        print(f"Error: {e}")
    
    # Backup with filters
    try:
        backup_file = create_backup_archive_with_filters(
            "/path/to/source/directory",
            exclude_patterns=["*.log", ".git", "__pycache__", "*.pyc", "node_modules"]
        )
        print(f"Filtered backup created successfully: {backup_file}")
    except FileNotFoundError as e:
        print(f"Error: {e}")

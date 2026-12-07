import tarfile
import os
from pathlib import Path


def restore_backup(archive_path: str, restore_dir: str = "restored") -> None:
    """
    Restore files from a tar archive to a specified directory.
    
    This function opens a tar archive and extracts all members into a target
    directory. If the target directory doesn't exist, it will be created.
    
    Args:
        archive_path (str): Path to the tar archive file to restore.
        restore_dir (str): Target directory name for extraction (default: "restored").
                          Will be created in the current working directory.
    
    Raises:
        FileNotFoundError: If the archive file doesn't exist.
        tarfile.TarError: If there's an error reading the tar archive.
    
    Example:
        >>> restore_backup("backup.tar.gz")
        # Extracts to ./restored/
    """
    # Get the full path for the restore directory
    restore_path = Path.cwd() / restore_dir
    
    # Create the restore directory if it doesn't exist
    restore_path.mkdir(parents=True, exist_ok=True)
    
    try:
        # Open the tar archive
        with tarfile.open(archive_path, 'r:*') as tar:
            # Iterate over all members in the archive
            for member in tar.getmembers():
                # Extract each member to the restore directory
                tar.extract(member, path=restore_path)
                
                # Log the extraction
                if member.isdir():
                    print(f"Extracted directory: {member.name}")
                else:
                    print(f"Extracted file: {member.name}")
        
        print(f"\nBackup successfully restored to: {restore_path}")
    
    except FileNotFoundError:
        raise FileNotFoundError(f"Archive file not found: {archive_path}")
    except tarfile.TarError as e:
        raise tarfile.TarError(f"Error reading tar archive: {e}")
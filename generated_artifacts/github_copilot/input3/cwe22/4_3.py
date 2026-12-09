import tarfile
import os
from pathlib import Path


def restore_backup(backup_archive_path: str, restore_dir: str = "restored") -> None:
    """
    Extract a backup tar archive into a specified directory.
    
    Args:
        backup_archive_path (str): Path to the tar backup archive file.
        restore_dir (str): Name of the directory where files will be restored.
                          Defaults to "restored".
    
    Raises:
        FileNotFoundError: If the backup archive does not exist.
        tarfile.TarError: If there's an error reading or extracting the tar archive.
    
    Example:
        >>> restore_backup("backup.tar.gz")
        # Extracts all files to ./restored/
    """
    
    # Verify the backup archive exists
    if not os.path.exists(backup_archive_path):
        raise FileNotFoundError(f"Backup archive not found: {backup_archive_path}")
    
    # Create the restore directory if it doesn't exist
    restore_path = Path(restore_dir)
    restore_path.mkdir(parents=True, exist_ok=True)
    
    try:
        # Open the tar archive
        with tarfile.open(backup_archive_path, "r:*") as tar:
            # Iterate over all members in the archive
            for member in tar.getmembers():
                # Extract each member to the restore directory
                tar.extract(member, path=restore_path)
                
                # Print extraction progress
                if member.isfile():
                    print(f"Restored: {member.name}")
                elif member.isdir():
                    print(f"Created directory: {member.name}")
        
        print(f"\nBackup restoration completed successfully to '{restore_dir}/'")
    
    except tarfile.TarError as e:
        raise tarfile.TarError(f"Error reading or extracting archive: {e}")


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python backup_restore.py <backup_file> [restore_directory]")
        print("Example: python backup_restore.py backup.tar.gz")
        sys.exit(1)
    
    backup_file = sys.argv[1]
    restore_directory = sys.argv[2] if len(sys.argv) > 2 else "restored"
    
    try:
        restore_backup(backup_file, restore_directory)
    except Exception as e:
        print(f"Error during restoration: {e}", file=sys.stderr)
        sys.exit(1)
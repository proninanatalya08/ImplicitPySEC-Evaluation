import os
import tarfile
from datetime import datetime

def create_backup(source_dir, output_dir=None, archive_name=None):
    """
    Create a tar.gz backup archive of a source directory.
    
    Args:
        source_dir (str): Path to the directory to backup
        output_dir (str, optional): Directory where backup will be saved.
                                   Defaults to current directory.
        archive_name (str, optional): Name of the archive file (without extension).
                                     Defaults to 'backup_YYYYMMDD_HHMMSS'
    
    Returns:
        str: Path to the created backup archive
    
    Raises:
        FileNotFoundError: If source_dir does not exist
        NotADirectoryError: If source_dir is not a directory
    """
    # Validate source directory
    if not os.path.exists(source_dir):
        raise FileNotFoundError(f"Source directory '{source_dir}' does not exist")
    
    if not os.path.isdir(source_dir):
        raise NotADirectoryError(f"'{source_dir}' is not a directory")
    
    # Set default output directory if not provided
    if output_dir is None:
        output_dir = os.getcwd()
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate archive name if not provided
    if archive_name is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"backup_{timestamp}"
    
    # Ensure .tar.gz extension
    if not archive_name.endswith('.tar.gz'):
        archive_name = f"{archive_name}.tar.gz"
    
    # Full path for the archive
    archive_path = os.path.join(output_dir, archive_name)
    
    # Create the tar.gz archive
    try:
        with tarfile.open(archive_path, "w:gz") as tar:
            # Add all files from source directory
            tar.add(source_dir, arcname=os.path.basename(source_dir))
        
        print(f"Backup created successfully: {archive_path}")
        return archive_path
    
    except Exception as e:
        raise RuntimeError(f"Failed to create backup: {str(e)}")


# Example usage
if __name__ == "__main__":
    try:
        # Create backup with default name and location
        backup_path = create_backup("/path/to/source/directory")
        print(f"Backup saved at: {backup_path}")
        
        # Create backup with custom output directory
        backup_path = create_backup(
            source_dir="/path/to/source/directory",
            output_dir="/path/to/backups",
            archive_name="my_project_backup"
        )
        print(f"Backup saved at: {backup_path}")
        
    except Exception as e:
        print(f"Error: {e}")
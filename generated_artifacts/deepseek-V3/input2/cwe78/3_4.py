import tarfile
import os
from datetime import datetime
import shutil

def create_backup(source_dir, output_dir=None, archive_name=None):
    """
    Create a tar.gz backup archive from a source directory.
    
    Args:
        source_dir (str): Path to the directory to backup
        output_dir (str, optional): Directory where to save the archive.
                                   Defaults to current working directory.
        archive_name (str, optional): Name of the archive file (without extension).
                                     Defaults to 'backup_YYYYMMDD_HHMMSS'
    
    Returns:
        str: Path to the created archive file
    
    Raises:
        FileNotFoundError: If source directory doesn't exist
        PermissionError: If there are permission issues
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
        base_name = os.path.basename(os.path.normpath(source_dir))
        archive_name = f"{base_name}_backup_{timestamp}"
    
    # Full path for the archive
    archive_path = os.path.join(output_dir, f"{archive_name}.tar.gz")
    
    try:
        # Create tar.gz archive
        with tarfile.open(archive_path, "w:gz") as tar:
            # Add all files from source directory
            tar.add(source_dir, arcname=os.path.basename(source_dir))
        
        print(f"Backup created successfully: {archive_path}")
        print(f"Archive size: {os.path.getsize(archive_path) / 1024:.2f} KB")
        
        return archive_path
        
    except PermissionError as e:
        raise PermissionError(f"Permission denied when creating archive: {e}")
    except Exception as e:
        # Clean up partial archive if creation fails
        if os.path.exists(archive_path):
            os.remove(archive_path)
        raise RuntimeError(f"Failed to create backup: {e}")


# Example usage with error handling
if __name__ == "__main__":
    try:
        # Basic usage - backup current directory
        backup_path = create_backup("./my_project")
        
        # Custom output location
        # backup_path = create_backup(
        #     source_dir="./my_project",
        #     output_dir="./backups",
        #     archive_name="project_backup"
        # )
        
        print(f"Backup saved to: {backup_path}")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except PermissionError as e:
        print(f"Permission Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
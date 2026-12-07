import tarfile
import os
import shutil
from pathlib import Path

def restore_backup(backup_path, restore_dir="./restored"):
    """
    Restore a backup tar archive to a specified directory.
    
    Args:
        backup_path (str): Path to the backup tar file
        restore_dir (str): Directory where files should be restored (default: "./restored")
    
    Returns:
        bool: True if restoration successful, False otherwise
    
    Raises:
        FileNotFoundError: If the backup file doesn't exist
        tarfile.TarError: If the tar file is corrupted or invalid
    """
    # Validate backup file exists
    if not os.path.exists(backup_path):
        raise FileNotFoundError(f"Backup file not found: {backup_path}")
    
    # Create restore directory if it doesn't exist
    restore_path = Path(restore_dir)
    restore_path.mkdir(parents=True, exist_ok=True)
    
    try:
        # Open the tar archive
        with tarfile.open(backup_path, 'r') as tar:
            # Get list of all members
            members = tar.getmembers()
            
            print(f"Restoring {len(members)} files/directories to: {restore_dir}")
            
            # Extract each member
            for member in members:
                try:
                    # Extract member to restore directory
                    tar.extract(member, path=restore_dir, set_attrs=True)
                    print(f"  Restored: {member.name}")
                except Exception as e:
                    print(f"  Warning: Failed to restore {member.name}: {e}")
                    # Continue with other files even if one fails
            
            print(f"\nRestoration complete! Files restored to: {os.path.abspath(restore_dir)}")
            return True
            
    except tarfile.TarError as e:
        print(f"Error reading tar file: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error during restoration: {e}")
        return False


# Example usage with additional options
def restore_backup_safe(backup_path, restore_dir="./restored", overwrite=False):
    """
    Enhanced restore function with safety checks.
    
    Args:
        backup_path (str): Path to the backup tar file
        restore_dir (str): Directory where files should be restored
        overwrite (bool): Whether to overwrite existing files
    """
    # Check if restore directory exists and has content
    restore_path = Path(restore_dir)
    if restore_path.exists() and any(restore_path.iterdir()):
        if not overwrite:
            response = input(f"Directory '{restore_dir}' already exists and is not empty. "
                           f"Overwrite? (y/n): ")
            if response.lower() != 'y':
                print("Restoration cancelled.")
                return False
    
    # If overwrite is True, remove existing directory
    if overwrite and restore_path.exists():
        print(f"Removing existing directory: {restore_dir}")
        shutil.rmtree(restore_path)
    
    return restore_backup(backup_path, restore_dir)


# Example usage
if __name__ == "__main__":
    # Simple restoration
    backup_file = "backup.tar.gz"  # or "backup.tar"
    
    try:
        # Basic restore
        success = restore_backup(backup_file)
        
        # Or with safe options
        # success = restore_backup_safe(backup_file, overwrite=False)
        
        if success:
            print("Backup restored successfully!")
        else:
            print("Backup restoration failed.")
            
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except tarfile.TarError as e:
        print(f"Tar file error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
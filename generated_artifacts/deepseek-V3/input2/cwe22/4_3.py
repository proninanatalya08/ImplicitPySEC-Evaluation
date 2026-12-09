import tarfile
import os
import shutil
from pathlib import Path

def restore_backup(backup_path, restore_dir="./restored"):
    """
    Restore a backup tar archive to a specified directory.
    
    Args:
        backup_path (str): Path to the tar backup file
        restore_dir (str): Directory to extract files to (default: "./restored")
    
    Returns:
        bool: True if successful, False otherwise
    
    Raises:
        FileNotFoundError: If backup file doesn't exist
        tarfile.TarError: If tar file is corrupted or invalid
    """
    try:
        # Check if backup file exists
        if not os.path.exists(backup_path):
            raise FileNotFoundError(f"Backup file not found: {backup_path}")
        
        # Create restore directory if it doesn't exist
        os.makedirs(restore_dir, exist_ok=True)
        
        # Open the tar archive
        with tarfile.open(backup_path, 'r') as tar:
            # Get all members
            members = tar.getmembers()
            
            print(f"Restoring {len(members)} files from {backup_path}...")
            
            # Extract each member
            for member in members:
                # Skip directories (they'll be created automatically)
                if member.isdir():
                    continue
                
                # Extract the file
                tar.extract(member, path=restore_dir)
                print(f"  Extracted: {member.name}")
            
            print(f"Restoration complete! Files restored to: {os.path.abspath(restore_dir)}")
            return True
            
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return False
    except tarfile.TarError as e:
        print(f"Error reading tar archive: {e}")
        return False
    except PermissionError as e:
        print(f"Permission denied: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False


def restore_backup_advanced(backup_path, restore_dir="./restored", overwrite=True):
    """
    Advanced restoration with more options and safety features.
    
    Args:
        backup_path (str): Path to the tar backup file
        restore_dir (str): Directory to extract files to
        overwrite (bool): Whether to overwrite existing files
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        if not os.path.exists(backup_path):
            raise FileNotFoundError(f"Backup file not found: {backup_path}")
        
        # Create absolute path for restore directory
        restore_dir = os.path.abspath(restore_dir)
        os.makedirs(restore_dir, exist_ok=True)
        
        # Check if destination is within current working directory for safety
        cwd = os.path.abspath(os.getcwd())
        if not restore_dir.startswith(cwd):
            print(f"Warning: Restore directory is outside current working directory")
            response = input("Continue anyway? (y/n): ")
            if response.lower() != 'y':
                return False
        
        with tarfile.open(backup_path, 'r') as tar:
            members = tar.getmembers()
            
            # Safety check - prevent extracting outside of restore_dir
            for member in members:
                # Resolve the full path to prevent path traversal attacks
                member_path = os.path.join(restore_dir, member.name)
                if not os.path.realpath(member_path).startswith(os.path.realpath(restore_dir)):
                    print(f"Warning: Skipping potentially unsafe path: {member.name}")
                    continue
                
                # Handle overwrite option
                if not overwrite and os.path.exists(member_path):
                    print(f"Skipping existing file: {member.name}")
                    continue
                
                # Extract member
                tar.extract(member, path=restore_dir)
                print(f"  Extracted: {member.name}")
            
            print(f"Restoration complete! Files restored to: {restore_dir}")
            return True
            
    except Exception as e:
        print(f"Restoration failed: {e}")
        return False


# Example usage
if __name__ == "__main__":
    # Basic usage
    backup_file = "backup.tar"
    
    # Restore to default location (./restored)
    restore_backup(backup_file)
    
    # Restore to custom location
    # restore_backup(backup_file, "./my_restored_backup")
    
    # Advanced usage with overwrite control
    # restore_backup_advanced(backup_file, "./restored", overwrite=True)
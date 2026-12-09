import tarfile
import os
import shutil
from pathlib import Path

def restore_backup(backup_path, restore_dir="./restored"):
    """
    Restore a backup tar archive to a specified directory.
    
    Args:
        backup_path (str): Path to the backup tar file
        restore_dir (str): Directory to extract files into (default: "./restored")
    
    Returns:
        list: List of extracted file paths
    
    Raises:
        FileNotFoundError: If backup file doesn't exist
        tarfile.TarError: If tar file is corrupted or invalid
    """
    # Validate backup file exists
    if not os.path.exists(backup_path):
        raise FileNotFoundError(f"Backup file not found: {backup_path}")
    
    # Create restore directory if it doesn't exist
    os.makedirs(restore_dir, exist_ok=True)
    
    extracted_files = []
    
    try:
        # Open the tar archive in read mode
        with tarfile.open(backup_path, 'r') as tar:
            # Get list of all members
            members = tar.getmembers()
            
            print(f"Found {len(members)} items in backup archive")
            
            # Iterate over each member and extract
            for member in members:
                try:
                    # Extract member to restore directory
                    tar.extract(member, path=restore_dir)
                    extracted_files.append(member.name)
                    print(f"Extracted: {member.name}")
                    
                except Exception as e:
                    print(f"Error extracting {member.name}: {e}")
                    continue
                    
    except tarfile.TarError as e:
        raise tarfile.TarError(f"Failed to open or read tar archive: {e}")
    
    print(f"\nSuccessfully restored {len(extracted_files)} items to '{restore_dir}'")
    return extracted_files


# Example usage with error handling
if __name__ == "__main__":
    backup_file = "backup.tar.gz"  # Change to your backup file path
    
    try:
        # Restore to ./restored directory
        restored = restore_backup(backup_file)
        
        # Optional: Verify restoration
        print("\nRestored files:")
        for file in restored[:10]:  # Show first 10 files
            print(f"  - {file}")
        if len(restored) > 10:
            print(f"  ... and {len(restored) - 10} more files")
            
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except tarfile.TarError as e:
        print(f"Tar archive error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
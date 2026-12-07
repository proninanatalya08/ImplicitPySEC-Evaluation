import tarfile
import os
from pathlib import Path
from typing import Optional


def restore_backup(backup_path: str, restore_dir: str = "restored") -> None:
    """
    Restore files from a tar backup archive to a specified directory.
    
    Args:
        backup_path (str): Path to the tar backup archive file
        restore_dir (str): Target directory name for restoration (default: "restored")
    
    Raises:
        FileNotFoundError: If the backup archive doesn't exist
        tarfile.TarError: If the tar file is corrupted or invalid
        OSError: If directory creation or file extraction fails
    
    Example:
        >>> restore_backup("backup.tar.gz", "restored")
        Restoring backup: backup.tar.gz
        Extracted: file1.txt
        Extracted: file2.txt
        Extracted: subdir/file3.txt
        Backup restoration complete. Files restored to: /path/to/restored
    """
    
    # Verify backup file exists
    if not os.path.isfile(backup_path):
        raise FileNotFoundError(f"Backup archive not found: {backup_path}")
    
    # Create the restoration directory in the current working directory
    restore_path = os.path.join(os.getcwd(), restore_dir)
    os.makedirs(restore_path, exist_ok=True)
    
    print(f"Restoring backup: {backup_path}")
    print(f"Target directory: {restore_path}")
    
    try:
        # Open the tar archive and iterate over members
        with tarfile.open(backup_path, 'r:*') as tar:
            for member in tar.getmembers():
                # Extract each member to the restore directory
                tar.extract(member, path=restore_path)
                print(f"Extracted: {member.name}")
        
        print(f"\nBackup restoration complete. Files restored to: {restore_path}")
        
    except tarfile.TarError as e:
        raise tarfile.TarError(f"Failed to read tar archive: {e}")
    except OSError as e:
        raise OSError(f"Failed to extract files: {e}")


def restore_backup_with_validation(
    backup_path: str,
    restore_dir: str = "restored",
    validate_members: bool = True
) -> dict:
    """
    Advanced backup restoration with optional member validation.
    
    Args:
        backup_path (str): Path to the tar backup archive file
        restore_dir (str): Target directory name for restoration (default: "restored")
        validate_members (bool): Whether to validate members before extraction (default: True)
    
    Returns:
        dict: Statistics about the restoration process
    
    Example:
        >>> stats = restore_backup_with_validation("backup.tar.gz")
        >>> print(stats)
        {'total_members': 15, 'extracted': 15, 'failed': 0, 'restore_path': '...'}
    """
    
    if not os.path.isfile(backup_path):
        raise FileNotFoundError(f"Backup archive not found: {backup_path}")
    
    restore_path = os.path.join(os.getcwd(), restore_dir)
    os.makedirs(restore_path, exist_ok=True)
    
    stats = {
        'total_members': 0,
        'extracted': 0,
        'failed': 0,
        'failed_items': [],
        'restore_path': restore_path
    }
    
    print(f"Restoring backup: {backup_path}")
    print(f"Target directory: {restore_path}")
    
    try:
        with tarfile.open(backup_path, 'r:*') as tar:
            members = tar.getmembers()
            stats['total_members'] = len(members)
            
            for member in members:
                try:
                    # Validate member if requested
                    if validate_members:
                        if member.isfile() and member.size < 0:
                            print(f"? Skipped (invalid size): {member.name}")
                            stats['failed'] += 1
                            stats['failed_items'].append(member.name)
                            continue
                    
                    # Extract member
                    tar.extract(member, path=restore_path)
                    stats['extracted'] += 1
                    print(f"? Extracted: {member.name}")
                    
                except Exception as e:
                    stats['failed'] += 1
                    stats['failed_items'].append(member.name)
                    print(f"? Failed to extract {member.name}: {e}")
        
        print(f"\nRestoration complete.")
        print(f"Total: {stats['total_members']} | Extracted: {stats['extracted']} | Failed: {stats['failed']}")
        print(f"Files restored to: {restore_path}\n")
        
    except tarfile.TarError as e:
        raise tarfile.TarError(f"Failed to read tar archive: {e}")
    
    return stats


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) > 1:
        backup_file = sys.argv[1]
        restore_dir_name = sys.argv[2] if len(sys.argv) > 2 else "restored"
        
        try:
            restore_backup(backup_file, restore_dir_name)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Usage: python backup_restore.py <backup_archive> [restore_directory]")
        print("Example: python backup_restore.py backup.tar.gz restored")

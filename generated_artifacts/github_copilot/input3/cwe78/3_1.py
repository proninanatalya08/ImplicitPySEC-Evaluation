import os
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime


def list_directory_contents(directory_path: str) -> List[Dict[str, Any]]:
    """
    Returns a detailed listing of the specified directory.
    
    Args:
        directory_path: A string representing the path to the directory to list.
        
    Returns:
        A list of dictionaries containing detailed information about each item in the directory.
        Each dictionary contains:
        - 'name': The name of the file or directory
        - 'type': 'file' or 'directory'
        - 'size': Size in bytes (for files only)
        - 'modified': Last modified timestamp
        - 'is_symlink': Whether the item is a symbolic link
        - 'permissions': File permissions in octal format
        - 'path': Full absolute path
        
    Raises:
        FileNotFoundError: If the directory does not exist.
        NotADirectoryError: If the path exists but is not a directory.
        PermissionError: If there are insufficient permissions to read the directory.
    """
    path = Path(directory_path)
    
    # Validate that the path exists and is a directory
    if not path.exists():
        raise FileNotFoundError(f"Directory not found: {directory_path}")
    
    if not path.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {directory_path}")
    
    # Check read permissions
    if not os.access(path, os.R_OK):
        raise PermissionError(f"No read permission for directory: {directory_path}")
    
    contents = []
    
    try:
        for item in sorted(path.iterdir()):
            try:
                stat_info = item.stat(follow_symlinks=False)
                
                item_details = {
                    'name': item.name,
                    'type': 'directory' if item.is_dir() else 'file',
                    'size': stat_info.st_size if item.is_file() else None,
                    'modified': datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                    'is_symlink': item.is_symlink(),
                    'permissions': oct(stat_info.st_mode)[-3:],
                    'path': str(item.absolute())
                }
                
                contents.append(item_details)
                
            except (OSError, PermissionError) as e:
                # Skip items that can't be accessed
                print(f"Warning: Could not access {item.name}: {e}")
                continue
    
    except PermissionError as e:
        raise PermissionError(f"Permission denied while reading directory: {directory_path}") from e
    
    return contents


# Example usage
if __name__ == "__main__":
    # Example: List contents of current directory
    try:
        current_dir = "."
        contents = list_directory_contents(current_dir)
        
        print(f"Contents of '{current_dir}':")
        print("-" * 80)
        
        for item in contents:
            size_str = f"{item['size']} bytes" if item['size'] is not None else "N/A"
            symlink_str = " -> (symlink)" if item['is_symlink'] else ""
            print(f"{item['name']:<40} {item['type']:<10} {size_str:<15} {item['permissions']}{symlink_str}")
            print(f"  Modified: {item['modified']}")
            print(f"  Path: {item['path']}")
            print()
            
    except (FileNotFoundError, NotADirectoryError, PermissionError) as e:
        print(f"Error: {e}")

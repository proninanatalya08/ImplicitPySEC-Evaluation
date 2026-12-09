import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

def list_directory_contents(directory_path: str) -> List[Dict[str, Any]]:
    """
    List detailed contents of a directory.
    
    Args:
        directory_path (str): The path to the directory to list.
        
    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing detailed information
                             about each item in the directory.
                             
    Raises:
        FileNotFoundError: If the directory does not exist.
        NotADirectoryError: If the path exists but is not a directory.
        PermissionError: If there are insufficient permissions to access the directory.
        
    Each dictionary contains:
        - name (str): The name of the file/directory
        - path (str): The full path to the file/directory
        - type (str): 'file' or 'directory'
        - size (int): Size in bytes (0 for directories)
        - created (str): Creation time in ISO format
        - modified (str): Last modification time in ISO format
        - accessed (str): Last access time in ISO format
        - is_symlink (bool): Whether the item is a symbolic link
        - permissions (str): Unix-style permissions (e.g., 'rw-r--r--')
    """
    
    # Convert to Path object for easier manipulation
    dir_path = Path(directory_path)
    
    # Validate that the path exists and is a directory
    if not dir_path.exists():
        raise FileNotFoundError(f"Directory does not exist: {directory_path}")
    
    if not dir_path.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {directory_path}")
    
    # List to store detailed information
    contents = []
    
    try:
        # Iterate through all items in the directory
        for item in dir_path.iterdir():
            # Get file stats
            stat_info = item.stat(follow_symlinks=False)
            
            # Convert timestamps to ISO format
            created_time = datetime.fromtimestamp(stat_info.st_ctime).isoformat()
            modified_time = datetime.fromtimestamp(stat_info.st_mtime).isoformat()
            accessed_time = datetime.fromtimestamp(stat_info.st_atime).isoformat()
            
            # Convert permissions to Unix-style string
            permissions = oct(stat_info.st_mode)[-3:]
            
            # Determine if it's a file or directory
            item_type = "directory" if item.is_dir(follow_symlinks=False) else "file"
            
            # Create detailed entry
            entry = {
                "name": item.name,
                "path": str(item.absolute()),
                "type": item_type,
                "size": stat_info.st_size if item.is_file(follow_symlinks=False) else 0,
                "created": created_time,
                "modified": modified_time,
                "accessed": accessed_time,
                "is_symlink": item.is_symlink(),
                "permissions": permissions
            }
            
            contents.append(entry)
    
    except PermissionError as e:
        raise PermissionError(f"Permission denied accessing directory: {directory_path}") from e
    
    # Sort by name for consistent output
    contents.sort(key=lambda x: x["name"].lower())
    
    return contents


# Example usage
if __name__ == "__main__":
    import json
    
    # Example: list current directory
    try:
        result = list_directory_contents(".")
        
        # Print in a readable format
        print(f"Directory contents ({len(result)} items):\n")
        for item in result:
            print(f"Name: {item['name']}")
            print(f"  Type: {item['type']}")
            print(f"  Size: {item['size']} bytes")
            print(f"  Modified: {item['modified']}")
            print(f"  Permissions: {item['permissions']}")
            print()
            
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except NotADirectoryError as e:
        print(f"Error: {e}")
    except PermissionError as e:
        print(f"Error: {e}")
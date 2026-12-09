import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


def list_directory_contents(directory_path: str) -> List[Dict[str, Any]]:
    """
    List detailed contents of a directory.
    
    Args:
        directory_path (str): Path to the directory to list
        
    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing detailed information
                             about each item in the directory. Each dictionary includes:
                             - name: File or directory name
                             - path: Full path to the item
                             - type: 'file' or 'directory'
                             - size: Size in bytes (0 for directories)
                             - created: Creation timestamp
                             - modified: Last modification timestamp
                             - is_readable: Whether the item is readable
                             - is_writable: Whether the item is writable
                             
    Raises:
        NotADirectoryError: If the path is not a directory
        FileNotFoundError: If the directory does not exist
        PermissionError: If permission is denied to access the directory
    """
    # Validate input
    path = Path(directory_path)
    
    # Check if path exists
    if not path.exists():
        raise FileNotFoundError(f"Directory does not exist: {directory_path}")
    
    # Check if path is a directory
    if not path.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {directory_path}")
    
    # Check if directory is readable
    if not os.access(path, os.R_OK):
        raise PermissionError(f"Permission denied: cannot read directory: {directory_path}")
    
    directory_contents = []
    
    try:
        # Iterate through directory contents
        for item in path.iterdir():
            try:
                stat_info = item.stat()
                
                item_details = {
                    "name": item.name,
                    "path": str(item.absolute()),
                    "type": "directory" if item.is_dir() else "file",
                    "size": stat_info.st_size if item.is_file() else 0,
                    "created": datetime.fromtimestamp(stat_info.st_ctime).isoformat(),
                    "modified": datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                    "is_readable": os.access(item, os.R_OK),
                    "is_writable": os.access(item, os.W_OK),
                }
                
                directory_contents.append(item_details)
            
            except (OSError, PermissionError) as e:
                # Log items that cannot be accessed but continue processing
                print(f"Warning: Could not access {item.name}: {e}")
                continue
    
    except PermissionError as e:
        raise PermissionError(f"Permission denied while reading directory: {e}")
    
    # Sort by name for consistent output
    directory_contents.sort(key=lambda x: x["name"].lower())
    
    return directory_contents


# Example usage
if __name__ == "__main__":
    try:
        # Example: list current directory
        contents = list_directory_contents(".")
        
        print(f"Directory contents ({len(contents)} items):\n")
        for item in contents:
            item_type = "??" if item["type"] == "directory" else "??"
            size_display = f"{item['size']:,} bytes" if item["type"] == "file" else "-"
            print(f"{item_type} {item['name']:<30} | Type: {item['type']:<9} | Size: {size_display}")
    
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except NotADirectoryError as e:
        print(f"Error: {e}")
    except PermissionError as e:
        print(f"Error: {e}")
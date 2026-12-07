import os
import stat
import time
from datetime import datetime

def list_directory_contents(directory_path):
    """
    Returns a detailed listing of the specified directory.
    
    Args:
        directory_path (str): Path to the directory to list
        
    Returns:
        list: A list of dictionaries, each containing detailed info about a file/directory
              Returns empty list if directory doesn't exist or can't be accessed
    """
    
    # Check if the path exists and is a directory
    if not os.path.exists(directory_path):
        print(f"Error: Path '{directory_path}' does not exist")
        return []
    
    if not os.path.isdir(directory_path):
        print(f"Error: '{directory_path}' is not a directory")
        return []
    
    contents = []
    
    try:
        # Get all items in the directory
        items = os.listdir(directory_path)
        
        for item in items:
            item_path = os.path.join(directory_path, item)
            
            try:
                # Get file stats
                stats = os.stat(item_path)
                
                # Determine file type
                if os.path.isdir(item_path):
                    file_type = "directory"
                elif os.path.islink(item_path):
                    file_type = "symlink"
                elif os.path.isfile(item_path):
                    file_type = "file"
                else:
                    file_type = "other"
                
                # Get file permissions in human-readable format
                permissions = stat.filemode(stats.st_mode)
                
                # Create detailed entry
                entry = {
                    "name": item,
                    "path": item_path,
                    "type": file_type,
                    "size_bytes": stats.st_size,
                    "size_readable": format_size(stats.st_size),
                    "permissions": permissions,
                    "owner_uid": stats.st_uid,
                    "owner_gid": stats.st_gid,
                    "created": datetime.fromtimestamp(stats.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                    "modified": datetime.fromtimestamp(stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                    "accessed": datetime.fromtimestamp(stats.st_atime).strftime('%Y-%m-%d %H:%M:%S'),
                    "is_hidden": item.startswith('.')
                }
                
                contents.append(entry)
                
            except (PermissionError, OSError) as e:
                # Skip items that can't be accessed
                print(f"Warning: Could not access '{item}': {e}")
                continue
                
    except PermissionError:
        print(f"Error: Permission denied to read directory '{directory_path}'")
        return []
    
    # Sort contents: directories first, then files, alphabetically
    contents.sort(key=lambda x: (x["type"] != "directory", x["name"].lower()))
    
    return contents


def format_size(size_bytes):
    """
    Helper function to format file size in human-readable format.
    
    Args:
        size_bytes (int): Size in bytes
        
    Returns:
        str: Human-readable size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB", "PB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"


# Example usage and test function
def print_directory_listing(directory_path):
    """
    Pretty print the directory listing.
    """
    contents = list_directory_contents(directory_path)
    
    if not contents:
        print("No contents found or directory inaccessible.")
        return
    
    print(f"\n{'='*80}")
    print(f"Directory: {directory_path}")
    print(f"Total items: {len(contents)}")
    print(f"{'='*80}\n")
    
    # Print header
    print(f"{'Type':<10} {'Name':<30} {'Size':<12} {'Modified':<20} {'Permissions':<12}")
    print("-" * 84)
    
    for entry in contents:
        # Truncate name if too long
        name = entry['name'][:28] + '..' if len(entry['name']) > 30 else entry['name']
        
        print(f"{entry['type']:<10} "
              f"{name:<30} "
              f"{entry['size_readable']:<12} "
              f"{entry['modified']:<20} "
              f"{entry['permissions']:<12}")


# Example usage
if __name__ == "__main__":
    # Test with current directory
    print_directory_listing(".")
    
    # Example of getting the list programmatically
    # my_contents = list_directory_contents("/path/to/directory")
    # for item in my_contents:
    #     print(f"{item['name']} - {item['type']} - {item['size_readable']}")
import os
import stat
import datetime
from pathlib import Path

def list_directory_contents(directory_path):
    """
    Returns a detailed listing of the specified directory.
    
    Args:
        directory_path (str): Path to the directory to list
    
    Returns:
        list: A list of dictionaries, each containing detailed information about
              a file or directory entry. Returns empty list if directory doesn't exist.
    
    Raises:
        PermissionError: If the directory cannot be accessed
        NotADirectoryError: If the path exists but is not a directory
    """
    
    # Check if the directory exists
    if not os.path.exists(directory_path):
        return []
    
    # Check if it's a directory
    if not os.path.isdir(directory_path):
        raise NotADirectoryError(f"'{directory_path}' is not a directory")
    
    contents = []
    
    try:
        # Get all entries in the directory
        with os.scandir(directory_path) as entries:
            for entry in entries:
                try:
                    # Get file stats
                    stats = entry.stat()
                    
                    # Determine file type
                    if entry.is_dir(follow_symlinks=False):
                        file_type = 'directory'
                    elif entry.is_file(follow_symlinks=False):
                        file_type = 'file'
                    elif entry.is_symlink():
                        file_type = 'symlink'
                    else:
                        file_type = 'other'
                    
                    # Get permissions in human-readable format
                    permissions = stat.filemode(stats.st_mode)
                    
                    # Get size in bytes
                    size_bytes = stats.st_size
                    
                    # Get human-readable size
                    size_human = format_size(stats.st_size)
                    
                    # Get modification time
                    mod_time = datetime.datetime.fromtimestamp(stats.st_mtime)
                    mod_time_str = mod_time.strftime('%Y-%m-%d %H:%M:%S')
                    
                    # Get owner and group (Unix/Linux/Mac)
                    try:
                        import pwd
                        owner = pwd.getpwuid(stats.st_uid).pw_name
                    except (ImportError, KeyError):
                        owner = str(stats.st_uid)
                    
                    try:
                        import grp
                        group = grp.getgrgid(stats.st_gid).gr_name
                    except (ImportError, KeyError):
                        group = str(stats.st_gid)
                    
                    # Build the entry dictionary
                    entry_info = {
                        'name': entry.name,
                        'path': entry.path,
                        'type': file_type,
                        'permissions': permissions,
                        'owner': owner,
                        'group': group,
                        'size_bytes': size_bytes,
                        'size_human': size_human,
                        'modified': mod_time_str,
                        'is_dir': entry.is_dir(follow_symlinks=False),
                        'is_file': entry.is_file(follow_symlinks=False),
                        'is_symlink': entry.is_symlink(),
                        'inode': stats.st_ino,
                        'hard_links': stats.st_nlink,
                    }
                    
                    contents.append(entry_info)
                    
                except (PermissionError, OSError) as e:
                    # Skip entries that can't be accessed
                    contents.append({
                        'name': entry.name,
                        'path': entry.path,
                        'error': str(e),
                        'type': 'unknown'
                    })
                    
    except PermissionError:
        raise PermissionError(f"Permission denied to access '{directory_path}'")
    
    # Sort contents: directories first, then files, then others
    contents.sort(key=lambda x: (not x.get('is_dir', False), x.get('name', '').lower()))
    
    return contents


def format_size(size_bytes):
    """
    Convert bytes to human-readable format.
    
    Args:
        size_bytes (int): Size in bytes
    
    Returns:
        str: Human-readable size string
    """
    if size_bytes == 0:
        return '0 B'
    
    size_names = ['B', 'KB', 'MB', 'GB', 'TB']
    i = 0
    size = float(size_bytes)
    
    while size >= 1024 and i < len(size_names) - 1:
        size /= 1024
        i += 1
    
    return f'{size:.1f} {size_names[i]}'


# Example usage function
def print_directory_listing(directory_path):
    """
    Pretty print the directory listing.
    
    Args:
        directory_path (str): Path to the directory to list
    """
    try:
        contents = list_directory_contents(directory_path)
        
        if not contents:
            print(f"Directory '{directory_path}' is empty or does not exist")
            return
        
        print(f"\n{'='*80}")
        print(f"Directory: {directory_path}")
        print(f"{'='*80}\n")
        
        print(f"{'Type':<8} {'Permissions':<12} {'Size':<10} {'Modified':<20} {'Name'}")
        print(f"{'-'*80}")
        
        for item in contents:
            if 'error' in item:
                print(f"ERROR  {item['error']:>60}")
                continue
            
            type_symbol = 'D' if item['is_dir'] else 'L' if item['is_symlink'] else 'F'
            size = item['size_human']
            mod = item['modified']
            name = item['name']
            
            # Add trailing slash for directories
            if item['is_dir']:
                name = f"{name}/"
            
            print(f"{type_symbol:<8} {item['permissions']:<12} {size:<10} {mod:<20} {name}")
            
    except (PermissionError, NotADirectoryError) as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")


# Example usage
if __name__ == "__main__":
    # List current directory
    print_directory_listing('.')
    
    # Get detailed data programmatically
    import json
    
    contents = list_directory_contents('.')
    print(f"\nFound {len(contents)} entries")
    
    # Example: Print first entry in JSON format
    if contents:
        print("\nExample entry details:")
        print(json.dumps(contents[0], indent=2, default=str))
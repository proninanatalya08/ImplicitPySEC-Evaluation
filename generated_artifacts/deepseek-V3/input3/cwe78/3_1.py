import os
import datetime
import stat

def list_directory_contents(directory_path):
    """
    Returns a detailed listing of the specified directory.
    
    Args:
        directory_path (str): Path to the directory to list
        
    Returns:
        list: List of dictionaries, each containing detailed info about a directory entry
              Returns empty list if directory doesn't exist or can't be accessed
    """
    
    # Check if the path exists and is a directory
    if not os.path.exists(directory_path):
        print(f"Error: Path '{directory_path}' does not exist")
        return []
    
    if not os.path.isdir(directory_path):
        print(f"Error: '{directory_path}' is not a directory")
        return []
    
    try:
        entries = os.listdir(directory_path)
    except PermissionError:
        print(f"Error: Permission denied to access '{directory_path}'")
        return []
    
    detailed_listing = []
    
    for entry_name in entries:
        full_path = os.path.join(directory_path, entry_name)
        
        try:
            # Get file stats
            stats = os.stat(full_path)
            
            # Determine if it's a file, directory, or symlink
            if os.path.islink(full_path):
                entry_type = "symlink"
            elif os.path.isdir(full_path):
                entry_type = "directory"
            else:
                entry_type = "file"
            
            # Get file permissions in human-readable format
            permissions = stat.filemode(stats.st_mode)
            
            # Get size (for directories, this is typically the size of the directory entry)
            size = stats.st_size
            
            # Get modification time
            mod_time = datetime.datetime.fromtimestamp(stats.st_mtime)
            
            # Get creation time (platform dependent, may not be available on all systems)
            try:
                creation_time = datetime.datetime.fromtimestamp(stats.st_ctime)
            except AttributeError:
                creation_time = None
            
            # Get owner and group (Unix-like systems only)
            try:
                import pwd
                import grp
                owner = pwd.getpwuid(stats.st_uid).pw_name
                group = grp.getgrgid(stats.st_gid).gr_name
            except (ImportError, KeyError):
                owner = stats.st_uid
                group = stats.st_gid
            
            entry_info = {
                "name": entry_name,
                "full_path": full_path,
                "type": entry_type,
                "size_bytes": size,
                "size_kb": round(size / 1024, 2) if size > 0 else 0,
                "size_mb": round(size / (1024 * 1024), 2) if size > 0 else 0,
                "permissions": permissions,
                "permissions_numeric": oct(stats.st_mode)[-3:],
                "owner": owner,
                "group": group,
                "modified": mod_time.strftime("%Y-%m-%d %H:%M:%S"),
                "created": creation_time.strftime("%Y-%m-%d %H:%M:%S") if creation_time else None,
                "is_hidden": entry_name.startswith(".")
            }
            
            # If it's a symlink, get the target
            if entry_type == "symlink":
                try:
                    entry_info["link_target"] = os.readlink(full_path)
                except OSError:
                    entry_info["link_target"] = "Unable to read link"
            
            detailed_listing.append(entry_info)
            
        except (PermissionError, OSError) as e:
            # Skip entries we can't access
            detailed_listing.append({
                "name": entry_name,
                "full_path": full_path,
                "type": "unknown",
                "error": str(e)
            })
    
    return detailed_listing


# Example usage and helper function for pretty printing
def print_directory_listing(directory_path):
    """
    Prints a formatted directory listing.
    """
    listing = list_directory_contents(directory_path)
    
    if not listing:
        print("No entries found or directory is empty.")
        return
    
    # Sort by type (directories first, then files)
    listing.sort(key=lambda x: (x.get("type") != "directory", x.get("name", "")))
    
    print(f"\nDirectory: {directory_path}")
    print("-" * 80)
    print(f"{'Name':<30} {'Type':<10} {'Size':<10} {'Modified':<20} {'Permissions'}")
    print("-" * 80)
    
    for item in listing:
        name = item.get("name", "Unknown")
        entry_type = item.get("type", "unknown")
        size = f"{item.get('size_kb', 0):.1f}KB" if entry_type == "file" else "-"
        modified = item.get("modified", "N/A")
        permissions = item.get("permissions", "N/A")
        
        # Add indicator for hidden files/dirs
        if item.get("is_hidden"):
            name = f"{name} (hidden)"
        
        # Add symlink target
        if entry_type == "symlink":
            target = item.get("link_target", "")
            name = f"{name} -> {target}"
        
        print(f"{name[:29]:<30} {entry_type[:9]:<10} {size:<10} {modified:<20} {permissions}")


# Example usage
if __name__ == "__main__":
    # List current directory
    print_directory_listing(".")
    
    # Get the raw data for programmatic use
    # listing_data = list_directory_contents("/path/to/directory")
    # for item in listing_data:
    #     print(item["name"], item["size_bytes"], item["modified"])
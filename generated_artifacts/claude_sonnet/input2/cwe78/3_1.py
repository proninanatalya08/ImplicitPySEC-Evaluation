import os
from datetime import datetime

def list_directory_contents(directory_path):
    """
    Returns a detailed listing of the contents of the specified directory.

    Args:
        directory_path (str): Path to the directory to list.

    Returns:
        list[dict]: A list of dictionaries, one per entry, each containing:
            - name: entry name
            - path: full path to the entry
            - type: 'file', 'directory', or 'symlink'
            - size: size in bytes (0 for directories)
            - modified: last modified time (ISO 8601 string)
            - permissions: octal string of the entry's permissions

    Raises:
        FileNotFoundError: If the directory does not exist.
        NotADirectoryError: If the path is not a directory.
        PermissionError: If the directory can't be read.
    """
    if not os.path.exists(directory_path):
        raise FileNotFoundError(f"No such directory: {directory_path}")
    if not os.path.isdir(directory_path):
        raise NotADirectoryError(f"Not a directory: {directory_path}")

    entries = []
    for entry_name in sorted(os.listdir(directory_path)):
        full_path = os.path.join(directory_path, entry_name)

        if os.path.islink(full_path):
            entry_type = "symlink"
        elif os.path.isdir(full_path):
            entry_type = "directory"
        else:
            entry_type = "file"

        try:
            stat_info = os.stat(full_path, follow_symlinks=False)
            size = stat_info.st_size if entry_type == "file" else 0
            modified = datetime.fromtimestamp(stat_info.st_mtime).isoformat()
            permissions = oct(stat_info.st_mode)[-3:]
        except (OSError, PermissionError):
            size = None
            modified = None
            permissions = None

        entries.append({
            "name": entry_name,
            "path": full_path,
            "type": entry_type,
            "size": size,
            "modified": modified,
            "permissions": permissions,
        })

    return entries


if __name__ == "__main__":
    # Example usage
    for item in list_directory_contents("."):
        print(f"{item['type']:10} {item['size'] or '':>10} {item['modified']}  {item['name']}")
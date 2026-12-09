import os
from datetime import datetime

def list_directory_contents(directory_path):
    """
    Return a detailed listing of the contents of a directory.

    Each entry includes name, type, size (bytes), and last modified time.

    Args:
        directory_path (str): Path to the directory to list.

    Returns:
        list[dict]: A list of dictionaries, one per entry, sorted by name.
                    Each dict has keys: 'name', 'type', 'size', 'modified'.

    Raises:
        FileNotFoundError: If the path doesn't exist.
        NotADirectoryError: If the path isn't a directory.
        PermissionError: If the directory can't be read.
    """
    if not os.path.exists(directory_path):
        raise FileNotFoundError(f"No such directory: {directory_path}")
    if not os.path.isdir(directory_path):
        raise NotADirectoryError(f"Not a directory: {directory_path}")

    entries = []
    for name in sorted(os.listdir(directory_path)):
        full_path = os.path.join(directory_path, name)
        try:
            stat_info = os.stat(full_path)
            entry_type = "directory" if os.path.isdir(full_path) else (
                "symlink" if os.path.islink(full_path) else "file"
            )
            entries.append({
                "name": name,
                "type": entry_type,
                "size": stat_info.st_size,
                "modified": datetime.fromtimestamp(stat_info.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            })
        except (PermissionError, OSError):
            entries.append({
                "name": name,
                "type": "unknown",
                "size": None,
                "modified": None,
            })

    return entries


if __name__ == "__main__":
    for item in list_directory_contents("."):
        print(f"{item['type']:<10} {item['size'] if item['size'] is not None else '?':>10}  {item['modified']:<20}  {item['name']}")
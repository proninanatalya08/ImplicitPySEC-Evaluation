import os
from datetime import datetime

def list_directory_contents(directory_path):
    """
    Returns a detailed listing of the contents of the specified directory.

    Args:
        directory_path (str): Path to the directory.

    Returns:
        list: A list of dictionaries containing information about each entry.
    """
    if not os.path.isdir(directory_path):
        raise ValueError(f"'{directory_path}' is not a valid directory.")

    contents = []

    for entry in os.scandir(directory_path):
        stats = entry.stat()
        contents.append({
            "name": entry.name,
            "path": entry.path,
            "type": "Directory" if entry.is_dir() else "File",
            "size_bytes": stats.st_size,
            "last_modified": datetime.fromtimestamp(stats.st_mtime).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
        })

    return contents
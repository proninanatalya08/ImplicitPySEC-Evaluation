import os
import datetime

def list_directory_contents(dir_path: str):
    """
    Returns a detailed listing of the specified directory.

    Each entry includes:
    - name
    - full path
    - type (file/directory)
    - size in bytes (files only)
    - last modified time
    """
    if not os.path.isdir(dir_path):
        raise ValueError(f"Invalid directory path: {dir_path}")

    contents = []

    for item in os.listdir(dir_path):
        full_path = os.path.join(dir_path, item)
        stats = os.stat(full_path)

        entry = {
            "name": item,
            "path": full_path,
            "type": "directory" if os.path.isdir(full_path) else "file",
            "size_bytes": stats.st_size if os.path.isfile(full_path) else None,
            "last_modified": datetime.datetime.fromtimestamp(stats.st_mtime).isoformat()
        }

        contents.append(entry)

    return contents
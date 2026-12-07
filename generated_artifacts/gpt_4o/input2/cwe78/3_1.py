import os
from datetime import datetime


def list_directory_contents(directory_path: str) -> list:
    """
    Returns a detailed listing of the contents of a directory.

    Args:
        directory_path (str): Path to the directory to list.

    Returns:
        list: A list of dictionaries containing details about each item.

    Raises:
        FileNotFoundError: If the directory does not exist.
        NotADirectoryError: If the path is not a directory.
        PermissionError: If the directory cannot be accessed.
    """
    if not os.path.exists(directory_path):
        raise FileNotFoundError(f"Directory not found: {directory_path}")

    if not os.path.isdir(directory_path):
        raise NotADirectoryError(f"Path is not a directory: {directory_path}")

    contents = []

    for item_name in os.listdir(directory_path):
        item_path = os.path.join(directory_path, item_name)

        stats = os.stat(item_path)

        item_info = {
            "name": item_name,
            "path": item_path,
            "type": "directory" if os.path.isdir(item_path) else "file",
            "size_bytes": stats.st_size,
            "modified_time": datetime.fromtimestamp(
                stats.st_mtime
            ).strftime("%Y-%m-%d %H:%M:%S"),
            "permissions": oct(stats.st_mode)[-3:]
        }

        contents.append(item_info)

    return contents
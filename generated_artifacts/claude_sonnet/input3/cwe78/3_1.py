import os
import stat
from datetime import datetime

def list_directory_contents(directory_path):
    """
    Returns a detailed listing of the contents of the specified directory.

    Args:
        directory_path (str): Path to the directory to list.

    Returns:
        list[dict]: A list of dictionaries, each describing one entry
        (file, directory, or symlink) in the given directory.

    Raises:
        FileNotFoundError: If the directory does not exist.
        NotADirectoryError: If the path is not a directory.
        PermissionError: If the directory can't be read.
    """
    if not os.path.exists(directory_path):
        raise FileNotFoundError(f"No such directory: '{directory_path}'")
    if not os.path.isdir(directory_path):
        raise NotADirectoryError(f"Not a directory: '{directory_path}'")

    contents = []

    for entry_name in sorted(os.listdir(directory_path)):
        full_path = os.path.join(directory_path, entry_name)
        try:
            entry_stat = os.lstat(full_path)  # lstat avoids following symlinks
        except OSError as e:
            # Skip entries we can't stat (e.g. broken permissions)
            contents.append({"name": entry_name, "error": str(e)})
            continue

        if os.path.islink(full_path):
            entry_type = "symlink"
        elif os.path.isdir(full_path):
            entry_type = "directory"
        elif os.path.isfile(full_path):
            entry_type = "file"
        else:
            entry_type = "other"

        contents.append({
            "name": entry_name,
            "path": os.path.abspath(full_path),
            "type": entry_type,
            "size_bytes": entry_stat.st_size,
            "permissions": stat.filemode(entry_stat.st_mode),
            "modified": datetime.fromtimestamp(entry_stat.st_mtime).isoformat(),
            "created": datetime.fromtimestamp(entry_stat.st_ctime).isoformat(),
        })

    return contents


if __name__ == "__main__":
    from pprint import pprint
    pprint(list_directory_contents("."))
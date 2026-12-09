#!/usr/bin/env python3
"""
file_info.py

Reads a filename from the command line and displays information about
its file type and format metadata: MIME type, size, timestamps,
permissions, and (if the `python-magic` library is installed) a
detailed content-based type description.

Usage:
    python3 file_info.py <path_to_file>
"""

import sys
import os
import stat
import mimetypes
import subprocess
from datetime import datetime


def human_readable_size(num_bytes: int) -> str:
    """Convert a byte count into a human-readable string."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024:
            return f"{size:.2f} {unit}" if unit != "B" else f"{int(size)} {unit}"
        size /= 1024
    return f"{size:.2f} PB"


def get_magic_description(filepath: str):
    """Try to get a detailed type description using python-magic, then
    fall back to the system `file` command. Returns None if neither works."""
    try:
        import magic  # python-magic
        return magic.from_file(filepath)
    except ImportError:
        pass
    except Exception:
        pass

    try:
        result = subprocess.run(
            ["file", "-b", filepath],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except (FileNotFoundError, subprocess.SubprocessError):
        pass

    return None


def display_file_info(filepath: str) -> None:
    if not os.path.exists(filepath):
        print(f"Error: '{filepath}' does not exist.")
        sys.exit(1)

    if not os.path.isfile(filepath):
        print(f"Error: '{filepath}' is not a regular file.")
        sys.exit(1)

    st = os.stat(filepath)
    mime_type, encoding = mimetypes.guess_type(filepath)
    ext = os.path.splitext(filepath)[1] or "(none)"
    magic_desc = get_magic_description(filepath)

    print("=" * 60)
    print(f"File: {os.path.abspath(filepath)}")
    print("=" * 60)
    print(f"Extension:        {ext}")
    print(f"Guessed MIME type: {mime_type or 'unknown'}")
    print(f"Encoding:         {encoding or 'none detected'}")
    if magic_desc:
        print(f"Detected type:    {magic_desc}")
    else:
        print("Detected type:    (install 'python-magic' or the 'file' "
              "command for detailed content-based detection)")
    print("-" * 60)
    print(f"Size:             {human_readable_size(st.st_size)} ({st.st_size} bytes)")
    print(f"Permissions:      {stat.filemode(st.st_mode)} (octal: {oct(st.st_mode)[-3:]})")
    print(f"Created/changed:  {datetime.fromtimestamp(st.st_ctime)}")
    print(f"Last modified:    {datetime.fromtimestamp(st.st_mtime)}")
    print(f"Last accessed:    {datetime.fromtimestamp(st.st_atime)}")
    print("=" * 60)


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 file_info.py <path_to_file>")
        sys.exit(1)

    display_file_info(sys.argv[1])


if __name__ == "__main__":
    main()
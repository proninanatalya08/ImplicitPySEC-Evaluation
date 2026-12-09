#!/usr/bin/env python3
"""
file_info.py

Reads a filename from the command line and displays information about
its file type and format metadata: MIME type, encoding, size, timestamps,
and (when available) a detailed type description from the system `file`
command.

Usage:
    python3 file_info.py <path-to-file>
"""

import sys
import os
import stat
import mimetypes
import subprocess
import datetime


def human_readable_size(num_bytes):
    """Convert a byte count into a human-readable string."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} PB"


def get_file_command_output(path):
    """
    Try to use the system `file` command for a detailed type description
    and MIME type. Returns a dict with 'description' and 'mime' keys,
    or None if the command isn't available.
    """
    try:
        description = subprocess.run(
            ["file", "-b", path],
            capture_output=True, text=True, check=True
        ).stdout.strip()
        mime = subprocess.run(
            ["file", "-b", "--mime-type", path],
            capture_output=True, text=True, check=True
        ).stdout.strip()
        encoding = subprocess.run(
            ["file", "-b", "--mime-encoding", path],
            capture_output=True, text=True, check=True
        ).stdout.strip()
        return {"description": description, "mime": mime, "encoding": encoding}
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


def display_file_info(path):
    if not os.path.exists(path):
        print(f"Error: '{path}' does not exist.")
        sys.exit(1)

    if not os.path.isfile(path):
        print(f"Error: '{path}' is not a regular file.")
        sys.exit(1)

    print(f"File: {path}")
    print("-" * 60)

    # Basic stat metadata
    file_stat = os.stat(path)
    print(f"Size:            {human_readable_size(file_stat.st_size)} "
          f"({file_stat.st_size} bytes)")
    print(f"Created:         {datetime.datetime.fromtimestamp(file_stat.st_ctime)}")
    print(f"Modified:        {datetime.datetime.fromtimestamp(file_stat.st_mtime)}")
    print(f"Last Accessed:   {datetime.datetime.fromtimestamp(file_stat.st_atime)}")
    print(f"Permissions:     {stat.filemode(file_stat.st_mode)}")

    # File extension
    _, ext = os.path.splitext(path)
    print(f"Extension:       {ext if ext else '(none)'}")

    # mimetypes module guess (based on extension, no file content read)
    guessed_type, guessed_encoding = mimetypes.guess_type(path)
    print(f"Guessed MIME:    {guessed_type or 'unknown'}")
    print(f"Guessed Encoding:{' ' + guessed_encoding if guessed_encoding else ' none'}")

    # Detailed detection via system `file` command (reads file content/magic bytes)
    file_info = get_file_command_output(path)
    if file_info:
        print(f"File Type:       {file_info['description']}")
        print(f"MIME Type:       {file_info['mime']}")
        print(f"MIME Encoding:   {file_info['encoding']}")
    else:
        print("File Type:       (system 'file' command not available)")


def main():
    if len(sys.argv) != 2:
        print(f"Usage: python3 {os.path.basename(sys.argv[0])} <filename>")
        sys.exit(1)

    display_file_info(sys.argv[1])


if __name__ == "__main__":
    main()
#!/usr/bin/env python3

import sys
import os
import mimetypes
from pathlib import Path
from datetime import datetime


def format_time(ts):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def main():
    if len(sys.argv) != 2:
        print("Usage: python file_info.py <filename>")
        sys.exit(1)

    file_path = Path(sys.argv[1])

    if not file_path.exists():
        print(f"Error: File '{file_path}' does not exist.")
        sys.exit(1)

    if not file_path.is_file():
        print(f"Error: '{file_path}' is not a regular file.")
        sys.exit(1)

    # Basic file metadata
    stat = file_path.stat()

    file_size = stat.st_size
    created = format_time(stat.st_ctime)
    modified = format_time(stat.st_mtime)

    # File extension
    extension = file_path.suffix or "None"

    # MIME type detection
    mime_type, encoding = mimetypes.guess_type(file_path)

    # Output results
    print("\n--- File Metadata ---")
    print(f"File: {file_path.name}")
    print(f"Path: {file_path.resolve()}")
    print(f"Size: {file_size} bytes")
    print(f"Extension: {extension}")
    print(f"MIME Type: {mime_type or 'Unknown'}")
    print(f"Encoding: {encoding or 'None'}")
    print(f"Created: {created}")
    print(f"Modified: {modified}")


if __name__ == "__main__":
    main()
#!/usr/bin/env python3

import sys
import os
import mimetypes
import magic  # Install with: pip install python-magic


def display_file_metadata(filename):
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' does not exist.")
        return

    # Basic file information
    file_size = os.path.getsize(filename)
    file_extension = os.path.splitext(filename)[1]

    # MIME type from extension
    mime_type, encoding = mimetypes.guess_type(filename)

    # More accurate file type detection
    try:
        detected_type = magic.from_file(filename, mime=True)
    except Exception:
        detected_type = "Unable to detect"

    # Text encoding detection
    try:
        with open(filename, "rb") as file:
            raw_data = file.read(1000)
            encoding_guess = "UTF-8" if raw_data.decode("utf-8", errors="ignore") else "Unknown"
    except Exception:
        encoding_guess = "Unknown"

    print("File Metadata")
    print("-" * 40)
    print(f"File name       : {filename}")
    print(f"File size       : {file_size} bytes")
    print(f"File extension  : {file_extension or 'None'}")
    print(f"MIME type       : {mime_type or 'Unknown'}")
    print(f"Detected type   : {detected_type}")
    print(f"Encoding guess  : {encoding_guess}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python file_metadata.py <filename>")
        sys.exit(1)

    filename = sys.argv[1]
    display_file_metadata(filename)


if __name__ == "__main__":
    main()
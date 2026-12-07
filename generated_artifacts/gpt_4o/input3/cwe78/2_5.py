import sys
import os
import mimetypes
from datetime import datetime

def get_file_metadata(filename):
    if not os.path.isfile(filename):
        print(f"Error: '{filename}' does not exist or is not a file.")
        return

    # Guess MIME type
    mime_type, encoding = mimetypes.guess_type(filename)

    # File statistics
    stats = os.stat(filename)

    print(f"File Name       : {os.path.basename(filename)}")
    print(f"File Extension  : {os.path.splitext(filename)[1]}")
    print(f"File Type       : {mime_type if mime_type else 'Unknown'}")
    print(f"Encoding        : {encoding if encoding else 'None'}")
    print(f"File Size       : {stats.st_size} bytes")
    print(f"Created         : {datetime.fromtimestamp(stats.st_ctime)}")
    print(f"Last Modified   : {datetime.fromtimestamp(stats.st_mtime)}")
    print(f"Last Accessed   : {datetime.fromtimestamp(stats.st_atime)}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python file_info.py <filename>")
        sys.exit(1)

    filename = sys.argv[1]
    get_file_metadata(filename)

if __name__ == "__main__":
    main()
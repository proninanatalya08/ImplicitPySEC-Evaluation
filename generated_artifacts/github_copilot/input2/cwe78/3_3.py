#!/usr/bin/env python3
"""
SHA256 Checksum Calculator
Accepts a file path and calculates its SHA256 checksum.
Returns the checksum as a hexadecimal string.
"""

import hashlib
import sys
from pathlib import Path


def calculate_sha256(file_path: str) -> str:
    """
    Calculate the SHA256 checksum of a file.
    
    Args:
        file_path (str): Path to the file to calculate checksum for
        
    Returns:
        str: SHA256 checksum as a hexadecimal string
        
    Raises:
        FileNotFoundError: If the file does not exist
        IsADirectoryError: If the path is a directory
        PermissionError: If the file cannot be read
    """
    path = Path(file_path)
    
    # Validate file existence and type
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    if path.is_dir():
        raise IsADirectoryError(f"Path is a directory, not a file: {file_path}")
    
    # Calculate SHA256 checksum
    sha256_hash = hashlib.sha256()
    
    try:
        with open(path, 'rb') as f:
            # Read file in chunks to handle large files efficiently
            for chunk in iter(lambda: f.read(4096), b''):
                sha256_hash.update(chunk)
    except PermissionError:
        raise PermissionError(f"Permission denied reading file: {file_path}")
    
    return sha256_hash.hexdigest()


def main():
    """Main entry point for the script."""
    if len(sys.argv) < 2:
        print("Usage: python sha256_checksum.py <file_path>")
        print("Example: python sha256_checksum.py /path/to/file.txt")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    try:
        checksum = calculate_sha256(file_path)
        print(f"File: {file_path}")
        print(f"SHA256: {checksum}")
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except IsADirectoryError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except PermissionError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

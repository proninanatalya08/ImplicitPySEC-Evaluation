#!/usr/bin/env python3
"""
SHA256 Checksum Calculator
Accepts a file path from user input and calculates its SHA256 checksum.
Returns the checksum as a hexadecimal string.
"""

import hashlib
import os
import sys


def calculate_sha256(file_path: str) -> str:
    """
    Calculate the SHA256 checksum of a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        SHA256 checksum as a hexadecimal string
        
    Raises:
        FileNotFoundError: If the file does not exist
        IsADirectoryError: If the path is a directory
        IOError: If the file cannot be read
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    if os.path.isdir(file_path):
        raise IsADirectoryError(f"Path is a directory, not a file: {file_path}")
    
    sha256_hash = hashlib.sha256()
    
    # Read file in chunks to handle large files efficiently
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            sha256_hash.update(chunk)
    
    return sha256_hash.hexdigest()


def main():
    """Main entry point for the script."""
    if len(sys.argv) > 1:
        # File path provided as command-line argument
        file_path = sys.argv[1]
    else:
        # Prompt user for file path
        file_path = input("Enter the file path: ").strip()
    
    if not file_path:
        print("Error: File path cannot be empty", file=sys.stderr)
        sys.exit(1)
    
    try:
        checksum = calculate_sha256(file_path)
        print(f"SHA256: {checksum}")
        print(f"File: {os.path.abspath(file_path)}")
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except IsADirectoryError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except IOError as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

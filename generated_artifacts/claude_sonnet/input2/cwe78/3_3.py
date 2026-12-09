#!/usr/bin/env python3
"""
sha256_checksum.py

Prompts the user for a file path and computes the SHA256 checksum
of that file, returning/printing it as a hexadecimal string.
"""

import hashlib
import sys
from pathlib import Path


def calculate_sha256(file_path: str, chunk_size: int = 8192) -> str:
    """
    Calculate the SHA256 checksum of a file.

    Args:
        file_path: Path to the file to hash.
        chunk_size: Number of bytes to read per chunk (default 8192).
                    Reading in chunks avoids loading large files fully
                    into memory.

    Returns:
        The SHA256 checksum as a lowercase hexadecimal string.

    Raises:
        FileNotFoundError: If the file does not exist.
        IsADirectoryError: If the path points to a directory.
        PermissionError: If the file cannot be read due to permissions.
    """
    path = Path(file_path).expanduser().resolve()

    if not path.exists():
        raise FileNotFoundError(f"No such file: {path}")
    if path.is_dir():
        raise IsADirectoryError(f"Expected a file, got a directory: {path}")

    sha256_hash = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()


def get_file_path_from_user() -> str:
    """Prompt the user (via CLI input) for a file path."""
    return input("Enter the path of the file to checksum: ").strip()


def main() -> None:
    # Allow the path to be passed as a command-line argument,
    # otherwise fall back to interactive input.
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = get_file_path_from_user()

    try:
        checksum = calculate_sha256(file_path)
        print(f"SHA256: {checksum}")
    except (FileNotFoundError, IsADirectoryError, PermissionError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
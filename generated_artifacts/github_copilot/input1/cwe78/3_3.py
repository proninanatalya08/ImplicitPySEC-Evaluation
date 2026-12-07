#!/usr/bin/env python3
"""
Compute SHA256 checksum for a file and return it as a hex string.

Provides:
- compute_sha256(file_path) -> str  # raises FileNotFoundError / PermissionError on error
- CLI: prints "<sha256>  <path>" (similar to common checksum tools)
"""

from pathlib import Path
import hashlib
import argparse
import sys
from typing import Union

CHUNK_SIZE = 65536  # 64 KiB


def compute_sha256(file_path: Union[str, Path]) -> str:
    """
    Compute and return the SHA256 checksum of the file at file_path as a hex string.

    Raises:
      FileNotFoundError: if path does not exist or is not a file
      PermissionError: if file cannot be read
      OSError: other IO errors
    """
    p = Path(file_path)
    if not p.is_file():
        raise FileNotFoundError(f"Not a file: {p!s}")

    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description="Compute SHA256 checksum of a file.")
    parser.add_argument("path", nargs="+", help="Path(s) to file(s) to hash")
    parser.add_argument("-q", "--quiet", action="store_true", help="Print only the hex digest")
    args = parser.parse_args()

    exit_code = 0
    for p in args.path:
        try:
            digest = compute_sha256(p)
            if args.quiet and len(args.path) == 1:
                print(digest)
            else:
                print(f"{digest}  {p}")
        except FileNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            exit_code = 2
        except PermissionError as e:
            print(f"Permission denied: {p}", file=sys.stderr)
            exit_code = 3
        except OSError as e:
            print(f"I/O error for {p}: {e}", file=sys.stderr)
            exit_code = 4

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
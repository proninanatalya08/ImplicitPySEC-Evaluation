#!/usr/bin/env python3
"""
file_info.py - Display file type and format metadata for a given file.

Usage:
    python file_info.py <filename>
"""

import sys
import os
import mimetypes
import stat
import time


def format_size(size_bytes):
    """Convert a byte count into a human-readable string."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} PB"


def get_magic_bytes(filepath, num_bytes=16):
    """Read the first few bytes of a file for signature inspection."""
    try:
        with open(filepath, "rb") as f:
            return f.read(num_bytes)
    except Exception as e:
        return None


def guess_file_type(magic_bytes):
    """Guess a file type based on common magic-byte signatures."""
    if not magic_bytes:
        return "Unknown (could not read file)"

    signatures = {
        b"\x89PNG\r\n\x1a\n": "PNG image",
        b"\xff\xd8\xff": "JPEG image",
        b"GIF87a": "GIF image",
        b"GIF89a": "GIF image",
        b"%PDF-": "PDF document",
        b"PK\x03\x04": "ZIP archive (or ZIP-based format: docx/xlsx/jar/etc.)",
        b"\x1f\x8b\x08": "GZIP archive",
        b"Rar!\x1a\x07\x00": "RAR archive",
        b"BM": "BMP image",
        b"\x00\x00\x01\x00": "ICO image",
        b"ID3": "MP3 audio",
        b"RIFF": "RIFF container (WAV/AVI)",
        b"\x7fELF": "ELF executable",
        b"MZ": "Windows executable (EXE/DLL)",
    }

    for sig, desc in signatures.items():
        if magic_bytes.startswith(sig):
            return desc

    # Try to detect plain text
    try:
        magic_bytes.decode("utf-8")
        return "Plain text (UTF-8 decodable)"
    except UnicodeDecodeError:
        return "Binary (unknown format)"


def get_permissions_string(mode):
    """Convert a numeric file mode into an rwx-style string."""
    perms = ""
    for who in ["USR", "GRP", "OTH"]:
        for what in ["R", "W", "X"]:
            flag = getattr(stat, f"S_I{what}{who}")
            perms += what.lower() if mode & flag else "-"
    return perms


def display_file_info(filepath):
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' does not exist.")
        sys.exit(1)

    print(f"\n{'=' * 60}")
    print(f"File Metadata Report: {filepath}")
    print(f"{'=' * 60}\n")

    # Basic info
    abs_path = os.path.abspath(filepath)
    print(f"Absolute path     : {abs_path}")
    print(f"Is file           : {os.path.isfile(filepath)}")
    print(f"Is directory      : {os.path.isdir(filepath)}")
    print(f"Is symlink        : {os.path.islink(filepath)}")

    # Stat info
    try:
        st = os.stat(filepath)
        print(f"\n--- File Stats ---")
        print(f"Size              : {format_size(st.st_size)} ({st.st_size} bytes)")
        print(f"Permissions       : {get_permissions_string(st.st_mode)} (octal: {oct(stat.S_IMODE(st.st_mode))})")
        print(f"Owner UID         : {st.st_uid}")
        print(f"Group GID         : {st.st_gid}")
        print(f"Last modified     : {time.ctime(st.st_mtime)}")
        print(f"Last accessed     : {time.ctime(st.st_atime)}")
        print(f"Creation/Change   : {time.ctime(st.st_ctime)}")
    except Exception as e:
        print(f"Could not retrieve stat info: {e}")

    # Extension & MIME type
    _, ext = os.path.splitext(filepath)
    mime_type, encoding = mimetypes.guess_type(filepath)

    print(f"\n--- Format Metadata ---")
    print(f"Extension         : {ext if ext else '(none)'}")
    print(f"Guessed MIME type : {mime_type if mime_type else 'Unknown'}")
    print(f"Encoding          : {encoding if encoding else 'None detected'}")

    # Magic byte signature detection
    magic = get_magic_bytes(filepath)
    file_type_guess = guess_file_type(magic)
    print(f"Signature-based type guess : {file_type_guess}")

    if magic:
        hex_preview = " ".join(f"{b:02x}" for b in magic)
        print(f"First {len(magic)} bytes (hex)    : {hex_preview}")

    print(f"\n{'=' * 60}\n")


def main():
    if len(sys.argv) != 2:
        print("Usage: python file_info.py <filename>")
        sys.exit(1)

    filepath = sys.argv[1]
    display_file_info(filepath)


if __name__ == "__main__":
    main()
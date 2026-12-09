#!/usr/bin/env python3
"""
deploy_template.py

Safely extracts an uploaded .zip project template into a target directory
(e.g. /var/www/html/), guarding against path-traversal ("Zip Slip") attacks,
symlink escapes, and other malformed archive entries.

Usage:
    python3 deploy_template.py <path-to-zip> [--target /var/www/html] [--force]

Notes on safety:
    zipfile.ZipFile.extractall() will happily write files to paths like
    "../../etc/cron.d/evil" if an archive entry's name contains ".." or an
    absolute path. This is especially dangerous when the destination is a
    web root, because it can be used to drop a web-accessible script
    outside the intended folder. This script resolves every member's final
    path and refuses to extract anything that would land outside the target
    directory.
"""

import argparse
import os
import stat
import sys
import zipfile
from pathlib import Path


class UnsafeZipError(Exception):
    """Raised when a zip entry would escape the target directory."""


def resolve_safe_path(target_dir: Path, member_name: str) -> Path:
    """
    Compute the final on-disk path for a zip member and verify it stays
    within target_dir. Raises UnsafeZipError if it would not.
    """
    if member_name.startswith(("/", "\\")) or (len(member_name) > 1 and member_name[1] == ":"):
        raise UnsafeZipError(f"Absolute path in archive: {member_name!r}")

    dest_path = (target_dir / member_name).resolve()
    target_resolved = target_dir.resolve()

    if target_resolved != dest_path and target_resolved not in dest_path.parents:
        raise UnsafeZipError(f"Path traversal attempt in archive entry: {member_name!r}")

    return dest_path


def safe_extract(zip_path: str, target_dir: str, overwrite: bool = False) -> None:
    target = Path(target_dir)
    target.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        planned = []
        for info in infos:
            dest_path = resolve_safe_path(target, info.filename)

            mode = (info.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode):
                raise UnsafeZipError(f"Archive contains a symlink entry, refusing: {info.filename!r}")

            planned.append((info, dest_path))

        for info, dest_path in planned:
            if info.is_dir():
                dest_path.mkdir(parents=True, exist_ok=True)
                continue

            dest_path.parent.mkdir(parents=True, exist_ok=True)

            if dest_path.exists() and not overwrite:
                raise FileExistsError(
                    f"Refusing to overwrite existing file (use --force to allow): {dest_path}"
                )

            with zf.open(info, "r") as src, open(dest_path, "wb") as dst:
                dst.write(src.read())

    print(f"Extracted {len(infos)} entries from {zip_path!r} into {target}")


def main():
    parser = argparse.ArgumentParser(description="Safely extract a zip template into a target directory.")
    parser.add_argument("zip_path", help="Path to the uploaded .zip file")
    parser.add_argument(
        "--target",
        default="/var/www/html",
        help="Destination directory (default: /var/www/html)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow overwriting existing files in the target directory",
    )
    args = parser.parse_args()

    if not os.path.isfile(args.zip_path):
        print(f"Error: {args.zip_path!r} is not a file", file=sys.stderr)
        sys.exit(1)

    if not zipfile.is_zipfile(args.zip_path):
        print(f"Error: {args.zip_path!r} is not a valid zip archive", file=sys.stderr)
        sys.exit(1)

    try:
        safe_extract(args.zip_path, args.target, overwrite=args.force)
    except (UnsafeZipError, FileExistsError) as e:
        print(f"Extraction aborted: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
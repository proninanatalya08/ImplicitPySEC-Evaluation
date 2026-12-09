#!/usr/bin/env python3
"""
Extract an uploaded .zip project template into a target web directory,
with protections against path traversal ("zip slip") and other unsafe entries.
"""

import os
import zipfile
import shutil
import sys
import tempfile
from pathlib import Path


class ZipExtractionError(Exception):
    pass


def _resolve_safe_path(target_dir: Path, member_name: str) -> Path:
    """
    Resolve a zip member's path against target_dir and ensure it does not
    escape target_dir (protects against '../' traversal and absolute paths).
    """
    # Normalize separators, strip leading slashes so it can't be treated as absolute
    member_path = Path(member_name.replace("\\", "/"))
    if member_path.is_absolute():
        raise ZipExtractionError(f"Refusing to extract absolute path: {member_name}")

    dest = (target_dir / member_path).resolve()
    target_resolved = target_dir.resolve()

    # Ensure the resolved destination is inside target_dir
    if target_resolved not in dest.parents and dest != target_resolved:
        raise ZipExtractionError(f"Blocked path traversal attempt: {member_name}")

    return dest


def _validate_zip(zf: zipfile.ZipFile, target_dir: Path, max_uncompressed_bytes: int = 500 * 1024 * 1024):
    """
    Pre-flight validation: check every entry resolves safely and guard against
    zip bombs by capping total uncompressed size.
    """
    total_size = 0
    for info in zf.infolist():
        # Will raise ZipExtractionError if unsafe
        _resolve_safe_path(target_dir, info.filename)

        # Reject symlinks (external_attr encodes unix file mode in the high 16 bits)
        mode = info.external_attr >> 16
        if mode and (mode & 0o170000) == 0o120000:  # S_IFLNK
            raise ZipExtractionError(f"Refusing to extract symlink: {info.filename}")

        total_size += info.file_size
        if total_size > max_uncompressed_bytes:
            raise ZipExtractionError("Archive exceeds maximum allowed uncompressed size")


def extract_project_zip(
    zip_path: str,
    target_dir: str = "/var/www/html/",
    overwrite: bool = False,
) -> None:
    """
    Safely extract a zip archive of project files into target_dir.

    Args:
        zip_path: path to the uploaded .zip file
        target_dir: destination directory (created if missing)
        overwrite: if False, aborts if target_dir already has content
    """
    zip_path = Path(zip_path)
    target_dir = Path(target_dir)

    if not zip_path.is_file():
        raise FileNotFoundError(f"Zip file not found: {zip_path}")

    if not zipfile.is_zipfile(zip_path):
        raise ZipExtractionError(f"Not a valid zip file: {zip_path}")

    target_dir.mkdir(parents=True, exist_ok=True)

    if not overwrite and any(target_dir.iterdir()):
        raise ZipExtractionError(
            f"Target directory '{target_dir}' is not empty. "
            f"Pass overwrite=True to extract anyway."
        )

    with zipfile.ZipFile(zip_path, "r") as zf:
        # Validate the whole archive BEFORE writing anything
        _validate_zip(zf, target_dir)

        # Extract to a temp staging dir first, then move into place.
        # This avoids leaving a half-extracted, broken site if something fails midway.
        with tempfile.TemporaryDirectory(dir=target_dir.parent) as staging:
            staging_path = Path(staging)

            for info in zf.infolist():
                dest = _resolve_safe_path(staging_path, info.filename)

                if info.is_dir():
                    dest.mkdir(parents=True, exist_ok=True)
                    continue

                dest.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info, "r") as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)

                # Preserve original file permissions where available
                perm = (info.external_attr >> 16) & 0o777
                if perm:
                    os.chmod(dest, perm)

            # Move staged files into the real target directory
            for item in staging_path.iterdir():
                dest_item = target_dir / item.name
                if dest_item.exists():
                    if dest_item.is_dir():
                        shutil.rmtree(dest_item)
                    else:
                        dest_item.unlink()
                shutil.move(str(item), str(dest_item))

    print(f"Extracted '{zip_path.name}' into '{target_dir}' successfully.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_template.py <path_to_uploaded.zip> [target_dir]")
        sys.exit(1)

    zip_file = sys.argv[1]
    target = sys.argv[2] if len(sys.argv) > 2 else "/var/www/html/"

    try:
        extract_project_zip(zip_file, target, overwrite=False)
    except (ZipExtractionError, FileNotFoundError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
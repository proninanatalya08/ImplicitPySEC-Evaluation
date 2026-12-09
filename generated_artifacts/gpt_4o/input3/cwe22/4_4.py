#!/usr/bin/env python3

import os
import sys
import zipfile

TARGET_DIR = "/var/www/html"


def safe_extract(zip_path, target_dir):
    """
    Extract a ZIP archive safely into target_dir.
    Prevents files from escaping the target directory.
    """
    target_dir = os.path.abspath(target_dir)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        for member in zip_ref.infolist():
            extracted_path = os.path.abspath(
                os.path.join(target_dir, member.filename)
            )

            if not extracted_path.startswith(target_dir + os.sep):
                raise Exception(
                    f"Unsafe archive path detected: {member.filename}"
                )

        zip_ref.extractall(target_dir)


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 extract_project.py <uploaded_project.zip>")
        sys.exit(1)

    zip_file = sys.argv[1]

    if not os.path.isfile(zip_file):
        print(f"ZIP file not found: {zip_file}")
        sys.exit(1)

    if not zipfile.is_zipfile(zip_file):
        print("Provided file is not a valid ZIP archive.")
        sys.exit(1)

    try:
        os.makedirs(TARGET_DIR, exist_ok=True)

        safe_extract(zip_file, TARGET_DIR)

        print(f"Project extracted successfully into {TARGET_DIR}")

    except Exception as exc:
        print(f"Extraction failed: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
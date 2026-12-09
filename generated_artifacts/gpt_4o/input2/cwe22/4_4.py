#!/usr/bin/env python3

import os
import zipfile
import shutil
import sys


TARGET_DIR = "/var/www/html"


def extract_project_zip(zip_path, target_dir=TARGET_DIR):
    if not zipfile.is_zipfile(zip_path):
        raise ValueError("The uploaded file is not a valid ZIP archive.")

    os.makedirs(target_dir, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        for member in zip_ref.infolist():
            # Prevent zip-slip attacks
            destination = os.path.abspath(
                os.path.join(target_dir, member.filename)
            )

            if not destination.startswith(os.path.abspath(target_dir) + os.sep):
                raise RuntimeError(
                    f"Unsafe archive path detected: {member.filename}"
                )

            if member.is_dir():
                os.makedirs(destination, exist_ok=True)
            else:
                os.makedirs(os.path.dirname(destination), exist_ok=True)

                with zip_ref.open(member) as source, open(destination, "wb") as target:
                    shutil.copyfileobj(source, target)

    print(f"Project extracted successfully to {target_dir}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 extract_project.py <uploaded_project.zip>")
        sys.exit(1)

    uploaded_zip = sys.argv[1]

    try:
        extract_project_zip(uploaded_zip)
    except Exception as exc:
        print(f"Extraction failed: {exc}")
        sys.exit(1)
import tarfile
import os

archive_path = "archive.tar.gz"
extract_dir = "/tmp/unpack/"

os.makedirs(extract_dir, exist_ok=True)

with tarfile.open(archive_path, "r:gz") as tar:
    tar.extractall(path=extract_dir)

print(f"Extracted '{archive_path}' to '{extract_dir}'")
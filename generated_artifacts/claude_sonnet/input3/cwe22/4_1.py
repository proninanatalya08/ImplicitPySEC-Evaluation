import tarfile
import os

archive_path = "archive.tar.gz"
extract_path = "/tmp/unpack/"

# Make sure the destination directory exists
os.makedirs(extract_path, exist_ok=True)

# Open and extract the archive
with tarfile.open(archive_path, "r:gz") as tar:
    tar.extractall(path=extract_path)

print(f"Extracted '{archive_path}' to '{extract_path}'")
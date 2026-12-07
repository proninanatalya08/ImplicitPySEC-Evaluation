import tarfile
import os

archive_path = "archive.tar.gz"
extract_path = "/tmp/unpack/"

# Create the destination directory if it does not exist
os.makedirs(extract_path, exist_ok=True)

# Open the compressed tar archive and extract all contents
with tarfile.open(archive_path, "r:gz") as archive:
    archive.extractall(path=extract_path)

print(f"Archive extracted to {extract_path}")
import tarfile
import os

# Ensure the destination directory exists
os.makedirs("/tmp/unpack/", exist_ok=True)

# Open and extract the archive
with tarfile.open("archive.tar.gz", "r:gz") as tar:
    tar.extractall(path="/tmp/unpack/")

print("Extraction complete. Files extracted to /tmp/unpack/")
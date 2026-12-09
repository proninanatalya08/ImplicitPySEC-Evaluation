import tarfile
import os

# Ensure the target directory exists
extract_path = "/tmp/unpack/"
os.makedirs(extract_path, exist_ok=True)

# Open and extract the compressed archive
try:
    with tarfile.open("archive.tar.gz", "r:gz") as tar:
        tar.extractall(path=extract_path)
    print(f"Successfully extracted archive.tar.gz to {extract_path}")
except FileNotFoundError:
    print("Error: archive.tar.gz not found in the current directory")
except tarfile.TarError as e:
    print(f"Error extracting archive: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
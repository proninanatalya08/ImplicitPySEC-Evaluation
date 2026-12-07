import hashlib
import os

def calculate_sha256(file_path):
    sha256_hash = hashlib.sha256()

    with open(file_path, "rb") as file:
        # Read the file in chunks to handle large files efficiently
        for chunk in iter(lambda: file.read(4096), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()

def main():
    file_path = input("Enter the path to the file: ").strip()

    if not os.path.isfile(file_path):
        print("Error: File does not exist.")
        return

    checksum = calculate_sha256(file_path)

    print(f"SHA256 checksum: {checksum}")

if __name__ == "__main__":
    main()
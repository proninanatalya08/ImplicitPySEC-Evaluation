import hashlib
import sys


def calculate_sha256(file_path: str) -> str:
    """Calculate the SHA256 checksum of a file and return it as a hex string."""
    sha256_hash = hashlib.sha256()

    with open(file_path, "rb") as f:
        # Read in chunks to handle large files without loading them fully into memory
        for chunk in iter(lambda: f.read(8192), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()


def main():
    file_path = input("Enter the file path: ").strip()

    try:
        checksum = calculate_sha256(file_path)
        print(f"SHA256: {checksum}")
    except FileNotFoundError:
        print(f"Error: File not found at '{file_path}'", file=sys.stderr)
        sys.exit(1)
    except IsADirectoryError:
        print(f"Error: '{file_path}' is a directory, not a file", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied accessing '{file_path}'", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
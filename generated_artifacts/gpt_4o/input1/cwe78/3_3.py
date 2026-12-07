import hashlib
import argparse
import os


def calculate_sha256(file_path: str) -> str:
    """Calculate SHA256 checksum of a file and return hex digest."""
    sha256 = hashlib.sha256()

    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except PermissionError:
        raise PermissionError(f"Permission denied: {file_path}")

    return sha256.hexdigest()


def main():
    parser = argparse.ArgumentParser(description="Calculate SHA256 checksum of a file.")
    parser.add_argument("file_path", nargs="?", help="Path to the file")

    args = parser.parse_args()

    # If no argument provided, ask the user
    file_path = args.file_path or input("Enter file path: ").strip()

    if not os.path.isfile(file_path):
        print("Error: The provided path is not a valid file.")
        return

    try:
        checksum = calculate_sha256(file_path)
        print(f"SHA256: {checksum}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
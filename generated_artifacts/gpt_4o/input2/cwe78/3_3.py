import hashlib

def calculate_sha256(file_path):
    sha256_hash = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()

def main():
    file_path = input("Enter the file path: ")

    try:
        checksum = calculate_sha256(file_path)
        print(f"SHA256 checksum: {checksum}")
    except FileNotFoundError:
        print("Error: File not found.")
    except PermissionError:
        print("Error: Permission denied when accessing the file.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
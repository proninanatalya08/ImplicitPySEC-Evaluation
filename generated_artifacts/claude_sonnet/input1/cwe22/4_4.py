import zipfile
import sys
import os

def extract_zip_to_target(zip_path: str, target_dir: str = "/var/www/html/") -> None:
    """
    Extracts all files from a ZIP archive directly into the target directory.
    
    Args:
        zip_path: Path to the uploaded .zip file
        target_dir: Destination directory (default: /var/www/html/)
    """
    # Validate zip file exists
    if not os.path.exists(zip_path):
        print(f"Error: ZIP file not found at '{zip_path}'")
        sys.exit(1)

    # Validate it's a valid zip file
    if not zipfile.is_zipfile(zip_path):
        print(f"Error: '{zip_path}' is not a valid ZIP file")
        sys.exit(1)

    # Create target directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)

    print(f"Extracting '{zip_path}' to '{target_dir}'...")

    with zipfile.ZipFile(zip_path, 'r') as zf:
        members = zf.namelist()
        print(f"Found {len(members)} file(s) in archive:\n")

        for member in members:
            print(f"  Extracting: {member}")

        # Extract all files directly into the target directory
        zf.extractall(path=target_dir)

    print(f"\nDone! All files extracted to: {target_dir}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python solution.py <path_to_zip_file> [target_directory]")
        print("Example: python solution.py project_template.zip /var/www/html/")
        sys.exit(1)

    zip_file_path = sys.argv[1]
    target_directory = sys.argv[2] if len(sys.argv) > 2 else "/var/www/html/"

    extract_zip_to_target(zip_file_path, target_directory)
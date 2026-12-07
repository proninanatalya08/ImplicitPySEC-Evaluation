import os
import zipfile

def unzip_user_upload(zip_path):
    """
    Extracts all files from a user-uploaded ZIP archive into ./extracted_files/.

    Args:
        zip_path (str): Path to the .zip archive.

    Returns:
        str: Path to the extraction directory.
    """
    extract_dir = "./extracted_files/"

    # Create the extraction directory if it does not exist
    os.makedirs(extract_dir, exist_ok=True)

    # Extract all files from the ZIP archive
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(extract_dir)

    return extract_dir
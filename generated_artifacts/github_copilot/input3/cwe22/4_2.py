import zipfile
import os
from pathlib import Path


def unzip_user_upload(zip_path):
    """
    Extract all files from a ZIP archive to ./extracted_files/ directory.
    
    Args:
        zip_path (str): Path to the .zip archive file to extract
        
    Returns:
        str: Path to the extraction directory
        
    Raises:
        FileNotFoundError: If the zip file doesn't exist
        zipfile.BadZipFile: If the file is not a valid ZIP archive
        OSError: If there are permission or filesystem issues
    """
    # Define the extraction directory
    extract_dir = "./extracted_files/"
    
    # Create the extraction directory if it doesn't exist
    os.makedirs(extract_dir, exist_ok=True)
    
    # Validate that the file exists
    if not os.path.exists(zip_path):
        raise FileNotFoundError(f"ZIP file not found: {zip_path}")
    
    # Open and extract the ZIP file
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        print(f"Successfully extracted files to {extract_dir}")
        return extract_dir
    except zipfile.BadZipFile:
        raise zipfile.BadZipFile(f"Invalid ZIP file: {zip_path}")
    except Exception as e:
        raise OSError(f"Error extracting ZIP file: {e}")


# Example usage
if __name__ == "__main__":
    # Example: unzip_user_upload("user_data.zip")
    try:
        result = unzip_user_upload("user_data.zip")
        print(f"Files extracted to: {result}")
    except (FileNotFoundError, zipfile.BadZipFile, OSError) as e:
        print(f"Error: {e}")

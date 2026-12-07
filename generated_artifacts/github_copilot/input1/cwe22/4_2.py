import zipfile
import os
from pathlib import Path


def unzip_user_upload(zip_path):
    """
    Extract all files from a .zip archive to a specific directory.
    
    Args:
        zip_path (str): Path to the .zip archive to extract.
        
    Raises:
        FileNotFoundError: If the zip file doesn't exist.
        zipfile.BadZipFile: If the file is not a valid zip archive.
        PermissionError: If there's no permission to write to the extraction directory.
        
    Returns:
        str: Path to the extraction directory.
    """
    # Define the extraction directory
    extract_dir = "./extracted_files/"
    
    # Create the extraction directory if it doesn't exist
    Path(extract_dir).mkdir(parents=True, exist_ok=True)
    
    # Verify the zip file exists
    if not os.path.isfile(zip_path):
        raise FileNotFoundError(f"Zip file not found: {zip_path}")
    
    try:
        # Open and extract the zip file
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        print(f"Successfully extracted all files to '{extract_dir}'")
        return extract_dir
        
    except zipfile.BadZipFile:
        raise zipfile.BadZipFile(f"Invalid zip file: {zip_path}")
    except Exception as e:
        raise Exception(f"Error extracting zip file: {e}")


# Example usage
if __name__ == "__main__":
    try:
        # Replace 'user_upload.zip' with your actual zip file path
        result = unzip_user_upload("user_upload.zip")
        print(f"Extraction complete. Files are in: {result}")
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except zipfile.BadZipFile as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

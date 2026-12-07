import zipfile
import os
from pathlib import Path

def unzip_user_upload(zip_path):
    """
    Extract all files from a zip archive into ./extracted_files/ directory.
    
    Args:
        zip_path (str): Path to the .zip archive file
        
    Returns:
        bool: True if extraction was successful, False otherwise
        
    Raises:
        FileNotFoundError: If the zip file doesn't exist
        zipfile.BadZipFile: If the file is not a valid zip archive
    """
    # Define the extraction directory
    extract_dir = "./extracted_files/"
    
    # Create the extraction directory if it doesn't exist
    os.makedirs(extract_dir, exist_ok=True)
    
    try:
        # Open and extract the zip file
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Extract all files to the target directory
            zip_ref.extractall(extract_dir)
        
        print(f"Successfully extracted '{zip_path}' to '{extract_dir}'")
        print(f"Extracted {len(zip_ref.namelist())} files/folders")
        return True
        
    except FileNotFoundError:
        print(f"Error: The file '{zip_path}' does not exist.")
        raise
    except zipfile.BadZipFile:
        print(f"Error: '{zip_path}' is not a valid zip file.")
        raise
    except PermissionError:
        print(f"Error: Permission denied to read '{zip_path}' or write to '{extract_dir}'.")
        raise
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        raise

# Example usage:
if __name__ == "__main__":
    try:
        # Extract a zip file
        unzip_user_upload("user_upload.zip")
    except Exception as e:
        print(f"Extraction failed: {e}")
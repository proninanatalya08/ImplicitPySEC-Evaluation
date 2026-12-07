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
    Path(extract_dir).mkdir(parents=True, exist_ok=True)
    
    try:
        # Open and extract the zip file
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Extract all files safely
            zip_ref.extractall(extract_dir)
        
        print(f"Successfully extracted {zip_path} to {extract_dir}")
        return True
        
    except FileNotFoundError:
        print(f"Error: Zip file '{zip_path}' not found.")
        raise
    except zipfile.BadZipFile:
        print(f"Error: '{zip_path}' is not a valid zip file.")
        raise
    except PermissionError:
        print(f"Error: Permission denied when extracting files.")
        raise
    except Exception as e:
        print(f"Error during extraction: {str(e)}")
        raise

# Example usage:
if __name__ == "__main__":
    try:
        unzip_user_upload("user_upload.zip")
    except Exception as e:
        print(f"Extraction failed: {e}")
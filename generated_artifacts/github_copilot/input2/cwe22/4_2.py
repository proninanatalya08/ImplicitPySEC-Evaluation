import zipfile
import os
from pathlib import Path


def unzip_user_upload(zip_path):
    """
    Extract all files from a .zip archive into the ./extracted_files/ directory.
    
    Args:
        zip_path (str or Path): Path to the .zip archive to extract
        
    Returns:
        str: Path to the extraction directory (./extracted_files/)
        
    Raises:
        FileNotFoundError: If the zip file does not exist
        zipfile.BadZipFile: If the file is not a valid zip archive
        PermissionError: If there are permission issues creating directories or extracting files
    """
    
    # Define extraction directory
    extract_dir = "./extracted_files/"
    
    # Create extraction directory if it doesn't exist
    Path(extract_dir).mkdir(parents=True, exist_ok=True)
    
    # Validate that zip_path exists
    if not os.path.exists(zip_path):
        raise FileNotFoundError(f"Zip file not found: {zip_path}")
    
    try:
        # Open the zip file and extract all contents
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        print(f"Successfully extracted {zip_path} to {extract_dir}")
        return extract_dir
        
    except zipfile.BadZipFile as e:
        raise zipfile.BadZipFile(f"Invalid zip file: {zip_path}") from e
    except Exception as e:
        raise RuntimeError(f"Error extracting zip file: {str(e)}") from e


# Example usage
if __name__ == "__main__":
    # Example: unzip_user_upload("user_upload.zip")
    try:
        result = unzip_user_upload("user_upload.zip")
        print(f"Files extracted to: {result}")
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except zipfile.BadZipFile as e:
        print(f"Error: {e}")
    except RuntimeError as e:
        print(f"Error: {e}")

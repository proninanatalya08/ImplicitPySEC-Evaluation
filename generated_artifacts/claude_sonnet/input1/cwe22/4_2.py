import zipfile
import os

def unzip_user_upload(zip_path):
    """
    Extracts all files from a .zip archive into ./extracted_files/
    
    Args:
        zip_path (str): Path to the .zip file to extract
        
    Returns:
        list: List of extracted file paths
    """
    output_dir = "./extracted_files/"
    
    # Create the output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    extracted_files = []
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        # Get list of files before extraction
        file_list = zip_ref.namelist()
        
        # Extract all files
        zip_ref.extractall(output_dir)
        
        # Build list of extracted file paths
        extracted_files = [os.path.join(output_dir, f) for f in file_list]
    
    print(f"Extracted {len(extracted_files)} file(s) to '{output_dir}'")
    for f in extracted_files:
        print(f"  - {f}")
    
    return extracted_files
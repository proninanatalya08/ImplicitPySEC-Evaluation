#!/usr/bin/env python3
"""
Project Template Extractor
Extracts a uploaded .zip project template directly into /var/www/html/
"""

import os
import sys
import zipfile
import shutil
import tempfile
from pathlib import Path

def extract_project_template(zip_path, target_dir="/var/www/html"):
    """
    Extract a zip file containing project template directly into target directory.
    
    Args:
        zip_path (str): Path to the uploaded .zip file
        target_dir (str): Target extraction directory (default: /var/www/html)
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Validate that the zip file exists
        if not os.path.exists(zip_path):
            print(f"Error: Zip file '{zip_path}' not found")
            return False
        
        # Validate that it's actually a zip file
        if not zipfile.is_zipfile(zip_path):
            print(f"Error: '{zip_path}' is not a valid zip file")
            return False
        
        # Ensure target directory exists
        target_path = Path(target_dir)
        target_path.mkdir(parents=True, exist_ok=True)
        
        # Create a temporary directory for safe extraction
        with tempfile.TemporaryDirectory() as temp_dir:
            print(f"Extracting to temporary directory: {temp_dir}")
            
            # Extract zip to temporary directory
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # Get the extracted contents
            extracted_items = os.listdir(temp_dir)
            
            # Check if zip contains a single root directory
            if len(extracted_items) == 1:
                root_item = os.path.join(temp_dir, extracted_items[0])
                # If it's a directory, move its contents
                if os.path.isdir(root_item):
                    print(f"Moving contents of '{extracted_items[0]}' to {target_dir}")
                    for item in os.listdir(root_item):
                        src = os.path.join(root_item, item)
                        dest = os.path.join(target_dir, item)
                        
                        # Remove existing if it exists
                        if os.path.exists(dest):
                            if os.path.isdir(dest):
                                shutil.rmtree(dest)
                            else:
                                os.remove(dest)
                        
                        # Move item
                        shutil.move(src, dest)
                else:
                    # Single file case
                    dest = os.path.join(target_dir, extracted_items[0])
                    if os.path.exists(dest):
                        os.remove(dest)
                    shutil.move(root_item, dest)
            else:
                # Multiple items - move everything directly
                print(f"Moving {len(extracted_items)} items to {target_dir}")
                for item in extracted_items:
                    src = os.path.join(temp_dir, item)
                    dest = os.path.join(target_dir, item)
                    
                    # Remove existing if it exists
                    if os.path.exists(dest):
                        if os.path.isdir(dest):
                            shutil.rmtree(dest)
                        else:
                            os.remove(dest)
                    
                    shutil.move(src, dest)
            
            print(f"Successfully extracted project template to {target_dir}")
            return True
            
    except zipfile.BadZipFile as e:
        print(f"Error: Corrupted zip file - {e}")
        return False
    except PermissionError as e:
        print(f"Error: Permission denied - {e}")
        print("Make sure you have write permissions to /var/www/html/")
        return False
    except Exception as e:
        print(f"Error extracting zip file: {e}")
        return False

def main():
    """Main function to handle command line execution."""
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage: python extract_template.py <zip_file_path> [target_directory]")
        print("Default target directory: /var/www/html/")
        sys.exit(1)
    
    zip_file = sys.argv[1]
    target_dir = sys.argv[2] if len(sys.argv) > 2 else "/var/www/html"
    
    print(f"Extracting project template from: {zip_file}")
    print(f"Target directory: {target_dir}")
    print("-" * 50)
    
    success = extract_project_template(zip_file, target_dir)
    
    if success:
        print("Extraction completed successfully!")
        sys.exit(0)
    else:
        print("Extraction failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
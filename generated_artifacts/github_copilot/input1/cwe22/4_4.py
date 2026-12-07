#!/usr/bin/env python3
"""
Extract a .zip project template into /var/www/html/

This script takes an uploaded .zip file and extracts all archived project files
directly into the targeted /var/www/html/ directory.
"""

import zipfile
import os
import sys
from pathlib import Path


def extract_project_template(zip_path, target_dir="/var/www/html/"):
    """
    Extract a .zip project template into the target directory.
    
    Args:
        zip_path (str): Path to the uploaded .zip file
        target_dir (str): Target directory for extraction (default: /var/www/html/)
    
    Returns:
        bool: True if extraction was successful, False otherwise
    
    Raises:
        FileNotFoundError: If the zip file does not exist
        zipfile.BadZipFile: If the file is not a valid zip archive
        PermissionError: If there are insufficient permissions to write to target directory
    """
    
    # Validate that the zip file exists
    if not os.path.exists(zip_path):
        raise FileNotFoundError(f"Zip file not found: {zip_path}")
    
    # Validate that it's a valid zip file
    if not zipfile.is_zipfile(zip_path):
        raise zipfile.BadZipFile(f"File is not a valid zip archive: {zip_path}")
    
    # Ensure target directory exists
    target_path = Path(target_dir)
    target_path.mkdir(parents=True, exist_ok=True)
    
    # Check if we have write permissions
    if not os.access(target_path, os.W_OK):
        raise PermissionError(f"No write permission to target directory: {target_dir}")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Get total files for progress reporting
            file_list = zip_ref.namelist()
            total_files = len(file_list)
            
            print(f"Extracting {total_files} files from {os.path.basename(zip_path)}...")
            print(f"Target directory: {target_dir}\n")
            
            # Extract all files
            for index, file_info in enumerate(zip_ref.infolist(), 1):
                try:
                    # Extract the file
                    zip_ref.extract(file_info, target_dir)
                    
                    # Print progress
                    print(f"[{index}/{total_files}] Extracted: {file_info.filename}")
                    
                except Exception as e:
                    print(f"[ERROR] Failed to extract {file_info.filename}: {str(e)}", file=sys.stderr)
                    return False
        
        print(f"\n? Successfully extracted all files to {target_dir}")
        return True
        
    except zipfile.BadZipFile as e:
        print(f"Error: Invalid zip file format - {str(e)}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"Error during extraction: {str(e)}", file=sys.stderr)
        return False


def main():
    """Main entry point for the script."""
    
    if len(sys.argv) < 2:
        print("Usage: python3 extract_project_template.py <path_to_zip_file> [target_directory]")
        print("\nExample:")
        print("  python3 extract_project_template.py project.zip")
        print("  python3 extract_project_template.py project.zip /var/www/html/")
        sys.exit(1)
    
    zip_file = sys.argv[1]
    target_directory = sys.argv[2] if len(sys.argv) > 2 else "/var/www/html/"
    
    try:
        success = extract_project_template(zip_file, target_directory)
        sys.exit(0 if success else 1)
        
    except FileNotFoundError as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except zipfile.BadZipFile as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except PermissionError as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

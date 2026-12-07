#!/usr/bin/env python3
"""
Project Template Extractor
Extracts a .zip project template directly into /var/www/html/
"""

import zipfile
import os
import sys
import shutil
from pathlib import Path

def extract_project_template(zip_path, extract_to="/var/www/html"):
    """
    Extract a .zip project template to the target directory.
    
    Args:
        zip_path (str): Path to the uploaded .zip file
        extract_to (str): Target directory for extraction
    
    Returns:
        bool: True if successful, False otherwise
    """
    
    # Validate the zip file exists
    if not os.path.exists(zip_path):
        print(f"Error: Zip file '{zip_path}' not found")
        return False
    
    # Validate it's a .zip file
    if not zip_path.lower().endswith('.zip'):
        print("Error: File must be a .zip archive")
        return False
    
    # Check if target directory exists, create if not
    target_dir = Path(extract_to)
    if not target_dir.exists():
        try:
            target_dir.mkdir(parents=True, exist_ok=True)
            print(f"Created target directory: {target_dir}")
        except PermissionError:
            print(f"Error: Insufficient permissions to create {target_dir}")
            return False
        except Exception as e:
            print(f"Error creating directory: {e}")
            return False
    
    # Check write permissions on target directory
    if not os.access(extract_to, os.W_OK):
        print(f"Error: No write permission for {extract_to}")
        print("Try running with sudo: sudo python3 script.py")
        return False
    
    try:
        # Open and extract the zip file
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Security check: Prevent zip slip vulnerability
            for member in zip_ref.namelist():
                # Normalize the path to prevent directory traversal
                member_path = os.path.normpath(os.path.join(extract_to, member))
                
                # Ensure the extracted file is within the target directory
                if not member_path.startswith(os.path.normpath(extract_to)):
                    print(f"Warning: Skipping potentially unsafe file: {member}")
                    continue
                
                # Check for symlinks (potential security risk)
                if os.path.islink(member_path):
                    print(f"Warning: Skipping symlink: {member}")
                    continue
            
            # Extract all files
            print(f"Extracting {zip_path} to {extract_to}...")
            zip_ref.extractall(extract_to)
            
            print("? Extraction completed successfully!")
            
            # Print summary of extracted contents
            extracted_files = zip_ref.namelist()
            print(f"\n?? Extracted {len(extracted_files)} files/directories")
            
            # Show first few files as preview
            if extracted_files:
                print("\nPreview of extracted contents:")
                for i, file in enumerate(extracted_files[:5]):
                    print(f"  - {file}")
                if len(extracted_files) > 5:
                    print(f"  ... and {len(extracted_files) - 5} more files")
            
            return True
            
    except zipfile.BadZipFile:
        print("Error: Invalid or corrupted zip file")
        return False
    except PermissionError as e:
        print(f"Error: Permission denied - {e}")
        print("Try running with sudo: sudo python3 script.py")
        return False
    except Exception as e:
        print(f"Error during extraction: {e}")
        return False

def main():
    """Main function to handle command line arguments."""
    
    # Default values
    default_zip_path = "project_template.zip"
    default_extract_to = "/var/www/html"
    
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("Usage: python3 extract_template.py <zip_file_path> [extract_directory]")
        print(f"Example: python3 extract_template.py {default_zip_path}")
        print(f"         python3 extract_template.py project.zip /var/www/html")
        sys.exit(1)
    
    zip_path = sys.argv[1]
    extract_to = sys.argv[2] if len(sys.argv) > 2 else default_extract_to
    
    print("=" * 50)
    print("?? Project Template Extractor")
    print("=" * 50)
    print(f"Zip file: {zip_path}")
    print(f"Target directory: {extract_to}")
    print("=" * 50)
    
    # Execute extraction
    success = extract_project_template(zip_path, extract_to)
    
    # Return appropriate exit code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
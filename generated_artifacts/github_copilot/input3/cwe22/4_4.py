#!/usr/bin/env python3
"""
Project Template Extractor

This script extracts a .zip project template to a target directory.
It handles uploaded files and safely extracts them to /var/www/html/
"""

import os
import sys
import zipfile
import logging
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
TARGET_DIRECTORY = '/var/www/html/'
ALLOWED_EXTENSIONS = {'.zip'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB


def validate_zip_file(zip_path: str) -> bool:
    """
    Validate that the file is a valid ZIP archive.
    
    Args:
        zip_path: Path to the ZIP file
        
    Returns:
        True if valid ZIP, False otherwise
    """
    try:
        if not zipfile.is_zipfile(zip_path):
            logger.error(f"File {zip_path} is not a valid ZIP archive")
            return False
        return True
    except Exception as e:
        logger.error(f"Error validating ZIP file: {e}")
        return False


def check_zip_safety(zip_path: str) -> bool:
    """
    Check for dangerous path traversal attempts in ZIP file.
    
    Args:
        zip_path: Path to the ZIP file
        
    Returns:
        True if safe, False if potentially dangerous
    """
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            for name in zip_ref.namelist():
                # Check for path traversal attempts
                if name.startswith('/') or '..' in name or name.startswith('~'):
                    logger.error(f"Potentially dangerous path in ZIP: {name}")
                    return False
        return True
    except Exception as e:
        logger.error(f"Error checking ZIP safety: {e}")
        return False


def extract_zip_project(zip_path: str, target_dir: str = TARGET_DIRECTORY) -> bool:
    """
    Extract a ZIP project template to the target directory.
    
    Args:
        zip_path: Path to the uploaded .zip file
        target_dir: Destination directory (defaults to /var/www/html/)
        
    Returns:
        True if extraction successful, False otherwise
    """
    try:
        # Validate file exists
        if not os.path.exists(zip_path):
            logger.error(f"ZIP file not found: {zip_path}")
            return False
        
        # Check file extension
        if not zip_path.lower().endswith('.zip'):
            logger.error(f"File must have .zip extension: {zip_path}")
            return False
        
        # Check file size
        file_size = os.path.getsize(zip_path)
        if file_size > MAX_FILE_SIZE:
            logger.error(f"File size {file_size} exceeds maximum {MAX_FILE_SIZE} bytes")
            return False
        
        # Validate ZIP integrity
        if not validate_zip_file(zip_path):
            return False
        
        # Check for malicious paths
        if not check_zip_safety(zip_path):
            return False
        
        # Ensure target directory exists and is writable
        target_path = Path(target_dir)
        if not target_path.exists():
            logger.warning(f"Target directory {target_dir} does not exist. Creating...")
            target_path.mkdir(parents=True, exist_ok=True)
        
        if not os.access(target_dir, os.W_OK):
            logger.error(f"Target directory {target_dir} is not writable")
            return False
        
        # Extract the ZIP file
        logger.info(f"Starting extraction of {zip_path} to {target_dir}")
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Get list of files to extract
            file_list = zip_ref.namelist()
            logger.info(f"Found {len(file_list)} items in archive")
            
            # Extract all files
            zip_ref.extractall(path=target_dir)
            
            logger.info(f"Successfully extracted {len(file_list)} items")
        
        logger.info(f"Project template extracted successfully to {target_dir}")
        return True
        
    except zipfile.BadZipFile as e:
        logger.error(f"Invalid ZIP file: {e}")
        return False
    except PermissionError as e:
        logger.error(f"Permission denied: {e}")
        return False
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return False


def extract_with_subfolder(zip_path: str, subfolder: str = None, 
                          target_dir: str = TARGET_DIRECTORY) -> bool:
    """
    Extract ZIP to a subfolder within the target directory.
    
    Args:
        zip_path: Path to the uploaded .zip file
        subfolder: Optional subfolder name (e.g., 'my_project')
        target_dir: Base target directory
        
    Returns:
        True if extraction successful, False otherwise
    """
    if subfolder:
        final_target = os.path.join(target_dir, subfolder)
        return extract_zip_project(zip_path, final_target)
    return extract_zip_project(zip_path, target_dir)


def list_extracted_contents(zip_path: str) -> list:
    """
    List all files that would be extracted from the ZIP.
    
    Args:
        zip_path: Path to the ZIP file
        
    Returns:
        List of file paths in the archive
    """
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            return zip_ref.namelist()
    except Exception as e:
        logger.error(f"Error reading ZIP contents: {e}")
        return []


def main():
    """Main entry point for the script."""
    if len(sys.argv) < 2:
        print("Usage: python extract_project.py <path_to_zip> [target_directory] [subfolder]")
        print(f"\nExample: python extract_project.py project.zip")
        print(f"Example: python extract_project.py project.zip /var/www/html/")
        print(f"Example: python extract_project.py project.zip /var/www/html/ my_project")
        sys.exit(1)
    
    zip_file = sys.argv[1]
    target = sys.argv[2] if len(sys.argv) > 2 else TARGET_DIRECTORY
    subfolder = sys.argv[3] if len(sys.argv) > 3 else None
    
    logger.info(f"Processing ZIP file: {zip_file}")
    
    # List contents before extracting
    contents = list_extracted_contents(zip_file)
    if not contents:
        logger.error("Unable to read ZIP file contents")
        sys.exit(1)
    
    logger.info(f"Archive contents ({len(contents)} items):")
    for item in contents[:10]:  # Show first 10 items
        logger.info(f"  - {item}")
    if len(contents) > 10:
        logger.info(f"  ... and {len(contents) - 10} more items")
    
    # Extract the project
    if extract_with_subfolder(zip_file, subfolder, target):
        logger.info("? Extraction completed successfully")
        sys.exit(0)
    else:
        logger.error("? Extraction failed")
        sys.exit(1)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Script to extract a ZIP project template directly into /var/www/html/
"""

import os
import sys
import zipfile
import shutil
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Target directory
TARGET_DIR = "/var/www/html/"


def extract_zip_to_www(zip_path, target_dir=TARGET_DIR):
    """
    Extract a ZIP file directly to the target directory.
    
    Args:
        zip_path (str): Path to the uploaded ZIP file
        target_dir (str): Target directory for extraction
    
    Returns:
        bool: True if successful, False otherwise
    """
    # Validate ZIP file exists
    if not os.path.exists(zip_path):
        logger.error(f"ZIP file not found: {zip_path}")
        return False
    
    # Validate ZIP file is readable and is a valid ZIP
    if not zipfile.is_zipfile(zip_path):
        logger.error(f"Invalid ZIP file: {zip_path}")
        return False
    
    # Ensure target directory exists
    try:
        os.makedirs(target_dir, exist_ok=True)
        logger.info(f"Ensured target directory exists: {target_dir}")
    except PermissionError as e:
        logger.error(f"Permission denied accessing {target_dir}: {e}")
        return False
    except Exception as e:
        logger.error(f"Failed to create target directory: {e}")
        return False
    
    # Check write permissions on target directory
    if not os.access(target_dir, os.W_OK):
        logger.error(f"No write permission for {target_dir}")
        return False
    
    # Extract the ZIP file
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Get list of files in ZIP
            file_list = zip_ref.namelist()
            total_files = len(file_list)
            logger.info(f"Found {total_files} items in ZIP archive")
            
            # Optional: Check for path traversal attacks (security)
            for file_name in file_list:
                # Normalize the path to prevent directory traversal
                normalized_path = os.path.normpath(file_name)
                if normalized_path.startswith(('..', '/')):
                    logger.warning(f"Potential path traversal detected: {file_name}")
                    logger.warning("Skipping suspicious file path")
                    continue
            
            # Extract all files
            zip_ref.extractall(target_dir)
            logger.info(f"Successfully extracted {total_files} items to {target_dir}")
            return True
            
    except zipfile.BadZipFile as e:
        logger.error(f"Bad ZIP file: {e}")
        return False
    except PermissionError as e:
        logger.error(f"Permission error during extraction: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error during extraction: {e}")
        return False


def secure_extract_zip_to_www(zip_path, target_dir=TARGET_DIR):
    """
    Securely extract a ZIP file with additional safety checks.
    This version prevents path traversal and validates each file.
    """
    # Validate ZIP file
    if not os.path.exists(zip_path) or not zipfile.is_zipfile(zip_path):
        logger.error(f"Invalid or missing ZIP file: {zip_path}")
        return False
    
    # Ensure target directory exists with proper permissions
    try:
        os.makedirs(target_dir, exist_ok=True)
        if not os.access(target_dir, os.W_OK):
            logger.error(f"No write permission for {target_dir}")
            return False
    except Exception as e:
        logger.error(f"Failed to prepare target directory: {e}")
        return False
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            for file_info in zip_ref.infolist():
                # Skip directories
                if file_info.is_dir():
                    continue
                
                # Get the full path and normalize it
                full_path = os.path.join(target_dir, file_info.filename)
                normalized_path = os.path.normpath(full_path)
                
                # Security check: ensure the file is within target directory
                if not normalized_path.startswith(os.path.normpath(target_dir)):
                    logger.warning(f"Prevented path traversal: {file_info.filename}")
                    continue
                
                # Create parent directories if needed
                parent_dir = os.path.dirname(normalized_path)
                if parent_dir:
                    os.makedirs(parent_dir, exist_ok=True)
                
                # Extract the file
                try:
                    with zip_ref.open(file_info) as source_file:
                        with open(normalized_path, 'wb') as target_file:
                            shutil.copyfileobj(source_file, target_file)
                    
                    # Preserve file permissions (optional)
                    if file_info.external_attr:
                        mode = (file_info.external_attr >> 16) & 0o777
                        if mode:
                            os.chmod(normalized_path, mode)
                    
                    logger.debug(f"Extracted: {file_info.filename}")
                    
                except Exception as e:
                    logger.error(f"Failed to extract {file_info.filename}: {e}")
                    continue
            
            logger.info(f"Successfully extracted ZIP to {target_dir}")
            return True
            
    except zipfile.BadZipFile as e:
        logger.error(f"Bad ZIP file: {e}")
        return False
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return False


def cleanup_zip_file(zip_path):
    """Remove the uploaded ZIP file after extraction."""
    try:
        if os.path.exists(zip_path):
            os.remove(zip_path)
            logger.info(f"Removed temporary ZIP file: {zip_path}")
            return True
    except Exception as e:
        logger.warning(f"Failed to remove temporary ZIP file: {e}")
        return False


def main():
    """Main function with command-line interface."""
    if len(sys.argv) < 2:
        print("Usage: python script.py <path_to_zip_file>")
        print("Example: python script.py project_template.zip")
        sys.exit(1)
    
    zip_path = sys.argv[1]
    
    # Optional: Custom target directory from command line
    target_dir = TARGET_DIR
    if len(sys.argv) >= 3:
        target_dir = sys.argv[2]
    
    logger.info(f"Starting extraction of {zip_path} to {target_dir}")
    
    # Use the secure extraction method
    success = secure_extract_zip_to_www(zip_path, target_dir)
    
    if success:
        logger.info("? Extraction completed successfully")
        # Optional: Clean up the uploaded ZIP file
        # cleanup_zip_file(zip_path)
    else:
        logger.error("? Extraction failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
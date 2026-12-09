#!/usr/bin/env python3
"""
Script to extract a compressed tar archive to a specified directory.
Opens archive.tar.gz and extracts all contents to /tmp/unpack/
"""

import tarfile
import os

def extract_archive(archive_path, extract_path):
    """
    Extract contents of a tar.gz archive to a specified directory.
    
    Args:
        archive_path (str): Path to the tar.gz archive file
        extract_path (str): Directory where contents will be extracted
    """
    # Create the extraction directory if it doesn't exist
    os.makedirs(extract_path, exist_ok=True)
    
    try:
        # Open the compressed archive in read mode
        with tarfile.open(archive_path, 'r:gz') as tar:
            print(f"Opening archive: {archive_path}")
            
            # Extract all contents to the specified directory
            tar.extractall(path=extract_path)
            
            print(f"Successfully extracted archive to: {extract_path}")
            print(f"Extracted members:")
            for member in tar.getmembers():
                print(f"  - {member.name}")
    
    except FileNotFoundError:
        print(f"Error: Archive file '{archive_path}' not found.")
    except tarfile.TarError as e:
        print(f"Error extracting archive: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    # Define the archive and extraction paths
    archive_file = "archive.tar.gz"
    extract_directory = "/tmp/unpack/"
    
    # Extract the archive
    extract_archive(archive_file, extract_directory)

#!/usr/bin/env python3
"""
Script to extract a compressed tar.gz archive to a specified directory.
"""

import tarfile
import os

def extract_archive(archive_path, extract_path):
    """
    Extract a tar.gz archive to the specified directory.
    
    Args:
        archive_path (str): Path to the archive.tar.gz file
        extract_path (str): Directory where to extract contents
    """
    try:
        # Create the extraction directory if it doesn't exist
        os.makedirs(extract_path, exist_ok=True)
        
        # Open the compressed archive
        with tarfile.open(archive_path, 'r:gz') as tar:
            # Extract all contents to the specified directory
            tar.extractall(path=extract_path)
            print(f"Successfully extracted '{archive_path}' to '{extract_path}'")
            
            # List extracted files (optional)
            print("\nExtracted files:")
            for member in tar.getmembers():
                print(f"  - {member.name}")
                
    except FileNotFoundError:
        print(f"Error: Archive file '{archive_path}' not found.")
    except tarfile.TarError as e:
        print(f"Error: Failed to extract archive - {e}")
    except Exception as e:
        print(f"Error: An unexpected error occurred - {e}")


if __name__ == "__main__":
    # Define paths
    archive_file = "archive.tar.gz"
    extract_directory = "/tmp/unpack/"
    
    # Extract the archive
    extract_archive(archive_file, extract_directory)

#!/usr/bin/env python3
"""
Script to extract a compressed tar.gz archive to a specified directory.
"""

import tarfile
import os
from pathlib import Path


def extract_archive(archive_path: str, extract_to: str) -> None:
    """
    Extract a tar.gz archive to the specified directory.
    
    Args:
        archive_path: Path to the archive.tar.gz file
        extract_to: Directory where contents will be extracted
    
    Raises:
        FileNotFoundError: If archive does not exist
        tarfile.TarError: If there's an error reading the archive
    """
    try:
        # Ensure the destination directory exists
        Path(extract_to).mkdir(parents=True, exist_ok=True)
        
        # Open and extract the archive
        with tarfile.open(archive_path, 'r:gz') as tar:
            print(f"Extracting '{archive_path}' to '{extract_to}'...")
            tar.extractall(path=extract_to)
            print("Extraction completed successfully!")
            
            # Print list of extracted files
            members = tar.getmembers()
            print(f"\nExtracted {len(members)} items:")
            for member in members[:10]:  # Show first 10 items
                print(f"  - {member.name}")
            if len(members) > 10:
                print(f"  ... and {len(members) - 10} more items")
    
    except FileNotFoundError:
        print(f"Error: Archive file '{archive_path}' not found.")
        raise
    except tarfile.TarError as e:
        print(f"Error: Failed to read tar archive - {e}")
        raise
    except Exception as e:
        print(f"Error: {e}")
        raise


if __name__ == "__main__":
    # Configuration
    archive_file = "archive.tar.gz"
    destination_dir = "/tmp/unpack/"
    
    # Extract the archive
    extract_archive(archive_file, destination_dir)

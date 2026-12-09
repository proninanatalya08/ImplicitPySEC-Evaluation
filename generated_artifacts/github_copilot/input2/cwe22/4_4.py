#!/usr/bin/env python3
"""
Project Template Extractor

This script extracts a .zip project template and places all files
directly into the /var/www/html/ directory.

Usage:
    python3 extract_project.py <path_to_zip_file>
"""

import os
import sys
import zipfile
import argparse
from pathlib import Path
from typing import Optional


# Configuration
TARGET_DIRECTORY = "/var/www/html/"
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB max file size
ALLOWED_EXTENSIONS = {'.py', '.js', '.html', '.css', '.json', '.xml', '.txt', '.md', '.sh', '.yml', '.yaml'}


class ProjectExtractor:
    """Handles extraction of .zip project templates to target directory."""

    def __init__(self, target_dir: str = TARGET_DIRECTORY):
        """
        Initialize the extractor.
        
        Args:
            target_dir: Target directory for extraction (default: /var/www/html/)
        """
        self.target_dir = target_dir
        self._validate_target_directory()

    def _validate_target_directory(self) -> None:
        """Validate that target directory exists and is writable."""
        if not os.path.exists(self.target_dir):
            raise FileNotFoundError(f"Target directory does not exist: {self.target_dir}")
        
        if not os.path.isdir(self.target_dir):
            raise NotADirectoryError(f"Target path is not a directory: {self.target_dir}")
        
        if not os.access(self.target_dir, os.W_OK):
            raise PermissionError(f"No write permission for target directory: {self.target_dir}")

    def _is_safe_path(self, member_path: str) -> bool:
        """
        Check if the member path is safe and doesn't escape the target directory.
        
        Args:
            member_path: Path of the member in the zip file
            
        Returns:
            True if safe, False otherwise
        """
        # Resolve to absolute path to prevent directory traversal
        full_path = os.path.abspath(os.path.join(self.target_dir, member_path))
        target_abs = os.path.abspath(self.target_dir)
        
        # Ensure the resolved path starts with target directory
        return full_path.startswith(target_abs)

    def _get_file_info(self, zip_file: zipfile.ZipFile, member: zipfile.ZipInfo) -> dict:
        """Get information about a zip member."""
        return {
            'filename': member.filename,
            'file_size': member.file_size,
            'compress_size': member.compress_size,
            'is_dir': member.is_dir(),
        }

    def extract(self, zip_path: str, verbose: bool = False) -> dict:
        """
        Extract a .zip project template to target directory.
        
        Args:
            zip_path: Path to the .zip file to extract
            verbose: Print detailed extraction information
            
        Returns:
            Dictionary with extraction results and statistics
            
        Raises:
            FileNotFoundError: If zip file doesn't exist
            zipfile.BadZipFile: If file is not a valid zip
            PermissionError: If insufficient permissions
        """
        # Validate zip file
        if not os.path.exists(zip_path):
            raise FileNotFoundError(f"Zip file not found: {zip_path}")
        
        if not zipfile.is_zipfile(zip_path):
            raise zipfile.BadZipFile(f"Not a valid zip file: {zip_path}")

        stats = {
            'total_files': 0,
            'extracted_files': 0,
            'extracted_dirs': 0,
            'skipped_files': 0,
            'total_size': 0,
            'skipped': [],
            'errors': []
        }

        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                members = zip_ref.namelist()
                stats['total_files'] = len(members)

                if verbose:
                    print(f"?? Found {len(members)} items in archive")
                    print(f"?? Target directory: {self.target_dir}\n")

                for member in members:
                    try:
                        # Security check: prevent directory traversal
                        if not self._is_safe_path(member):
                            error_msg = f"Path traversal attempt blocked: {member}"
                            stats['errors'].append(error_msg)
                            stats['skipped_files'] += 1
                            if verbose:
                                print(f"??  BLOCKED: {error_msg}")
                            continue

                        member_info = zip_ref.getinfo(member)

                        # Check file size
                        if member_info.file_size > MAX_FILE_SIZE:
                            error_msg = f"File too large (>{MAX_FILE_SIZE/1024/1024}MB): {member}"
                            stats['errors'].append(error_msg)
                            stats['skipped_files'] += 1
                            stats['skipped'].append(member)
                            if verbose:
                                print(f"??  SKIPPED: {error_msg}")
                            continue

                        # Extract the file or directory
                        target_path = os.path.join(self.target_dir, member)

                        if member_info.is_dir():
                            # Create directory
                            os.makedirs(target_path, exist_ok=True)
                            stats['extracted_dirs'] += 1
                            if verbose:
                                print(f"?? Created directory: {member}")
                        else:
                            # Create parent directory if needed
                            os.makedirs(os.path.dirname(target_path), exist_ok=True)

                            # Extract file
                            with zip_ref.open(member) as source, open(target_path, 'wb') as target:
                                target.write(source.read())

                            stats['extracted_files'] += 1
                            stats['total_size'] += member_info.file_size

                            if verbose:
                                size_kb = member_info.file_size / 1024
                                print(f"?? Extracted: {member} ({size_kb:.1f} KB)")

                    except Exception as e:
                        error_msg = f"Error processing {member}: {str(e)}"
                        stats['errors'].append(error_msg)
                        stats['skipped_files'] += 1
                        if verbose:
                            print(f"? {error_msg}")

        except zipfile.BadZipFile as e:
            raise zipfile.BadZipFile(f"Failed to read zip file: {str(e)}")

        return stats


def format_bytes(bytes_size: float) -> str:
    """Format bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024
    return f"{bytes_size:.1f} TB"


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Extract a .zip project template to /var/www/html/ directory"
    )
    parser.add_argument(
        'zip_file',
        help='Path to the .zip project template file'
    )
    parser.add_argument(
        '-t', '--target',
        default=TARGET_DIRECTORY,
        help=f'Target directory (default: {TARGET_DIRECTORY})'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Print detailed extraction information'
    )

    args = parser.parse_args()

    try:
        extractor = ProjectExtractor(target_dir=args.target)
        
        print(f"?? Starting extraction...")
        print(f"?? Zip file: {args.zip_file}")
        print(f"?? Target: {args.target}\n")

        stats = extractor.extract(args.zip_file, verbose=args.verbose)

        # Print summary
        print("\n" + "=" * 60)
        print("? EXTRACTION COMPLETE")
        print("=" * 60)
        print(f"Total items in archive:  {stats['total_files']}")
        print(f"Files extracted:         {stats['extracted_files']}")
        print(f"Directories created:     {stats['extracted_dirs']}")
        print(f"Items skipped:           {stats['skipped_files']}")
        print(f"Total data extracted:    {format_bytes(stats['total_size'])}")
        print("=" * 60)

        if stats['errors']:
            print(f"\n??  {len(stats['errors'])} error(s) occurred:")
            for error in stats['errors']:
                print(f"   - {error}")
            return 1

        return 0

    except FileNotFoundError as e:
        print(f"? File Error: {e}", file=sys.stderr)
        return 1
    except zipfile.BadZipFile as e:
        print(f"? Invalid Zip File: {e}", file=sys.stderr)
        return 1
    except PermissionError as e:
        print(f"? Permission Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"? Unexpected Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

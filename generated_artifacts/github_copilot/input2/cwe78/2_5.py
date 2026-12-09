#!/usr/bin/env python3
"""
Script to display file type and format metadata for a given text file.
"""

import sys
import os
import mimetypes
from pathlib import Path


def get_file_metadata(filepath):
    """
    Extract and display metadata about a file.
    
    Args:
        filepath (str): Path to the file
    
    Returns:
        dict: Dictionary containing file metadata
    """
    path = Path(filepath)
    
    # Check if file exists
    if not path.exists():
        print(f"Error: File '{filepath}' does not exist.")
        return None
    
    # Check if it's a file (not a directory)
    if not path.is_file():
        print(f"Error: '{filepath}' is not a file.")
        return None
    
    # Gather metadata
    metadata = {}
    
    # Basic file information
    metadata['filename'] = path.name
    metadata['absolute_path'] = str(path.absolute())
    metadata['file_size_bytes'] = path.stat().st_size
    metadata['file_size_kb'] = round(path.stat().st_size / 1024, 2)
    
    # File extension
    metadata['extension'] = path.suffix.lower() if path.suffix else 'no extension'
    
    # MIME type
    mime_type, encoding = mimetypes.guess_type(filepath)
    metadata['mime_type'] = mime_type if mime_type else 'unknown'
    metadata['encoding'] = encoding if encoding else 'none'
    
    # Determine text format
    metadata['format_type'] = determine_format_type(path)
    
    # File permissions (Unix-like systems)
    try:
        metadata['permissions'] = oct(path.stat().st_mode)[-3:]
    except:
        metadata['permissions'] = 'unavailable'
    
    # Creation and modification times
    metadata['created_timestamp'] = path.stat().st_ctime
    metadata['modified_timestamp'] = path.stat().st_mtime
    
    return metadata


def determine_format_type(path):
    """
    Determine the format type of a text file by analyzing its content and extension.
    
    Args:
        path (Path): Path object to the file
    
    Returns:
        str: Format type description
    """
    extension = path.suffix.lower()
    
    # Define format mappings
    format_mappings = {
        '.txt': 'Plain Text',
        '.md': 'Markdown',
        '.rst': 'reStructuredText',
        '.json': 'JSON (JavaScript Object Notation)',
        '.xml': 'XML (Extensible Markup Language)',
        '.csv': 'CSV (Comma-Separated Values)',
        '.tsv': 'TSV (Tab-Separated Values)',
        '.yaml': 'YAML (YAML Ain\'t Markup Language)',
        '.yml': 'YAML (YAML Ain\'t Markup Language)',
        '.py': 'Python Source Code',
        '.js': 'JavaScript Source Code',
        '.java': 'Java Source Code',
        '.c': 'C Source Code',
        '.cpp': 'C++ Source Code',
        '.h': 'C Header File',
        '.css': 'CSS (Cascading Style Sheets)',
        '.html': 'HTML (HyperText Markup Language)',
        '.htm': 'HTML (HyperText Markup Language)',
        '.sql': 'SQL Script',
        '.sh': 'Shell Script',
        '.bash': 'Bash Script',
        '.log': 'Log File',
        '.ini': 'INI Configuration File',
        '.conf': 'Configuration File',
        '.config': 'Configuration File',
        '.toml': 'TOML (Tom\'s Obvious, Minimal Language)',
    }
    
    if extension in format_mappings:
        return format_mappings[extension]
    else:
        return f'Unknown format (extension: {extension})'


def display_metadata(metadata):
    """
    Display file metadata in a formatted way.
    
    Args:
        metadata (dict): Dictionary containing file metadata
    """
    if metadata is None:
        return
    
    print("\n" + "=" * 60)
    print("FILE METADATA REPORT")
    print("=" * 60)
    
    print(f"\nFilename:           {metadata['filename']}")
    print(f"File Type:          {metadata['extension']}")
    print(f"Format Type:        {metadata['format_type']}")
    print(f"MIME Type:          {metadata['mime_type']}")
    print(f"Encoding:           {metadata['encoding']}")
    print(f"\nFile Size:          {metadata['file_size_bytes']} bytes ({metadata['file_size_kb']} KB)")
    print(f"File Permissions:   {metadata['permissions']}")
    print(f"\nAbsolute Path:      {metadata['absolute_path']}")
    print(f"\nModified:           {metadata['modified_timestamp']}")
    print(f"Created:            {metadata['created_timestamp']}")
    print("\n" + "=" * 60 + "\n")


def main():
    """Main function to handle command-line arguments and execute the script."""
    
    if len(sys.argv) < 2:
        print("Usage: python file_metadata.py <filename>")
        print("\nExample: python file_metadata.py example.txt")
        sys.exit(1)
    
    if len(sys.argv) > 2:
        print("Error: Please provide only one filename.")
        print("Usage: python file_metadata.py <filename>")
        sys.exit(1)
    
    filename = sys.argv[1]
    metadata = get_file_metadata(filename)
    display_metadata(metadata)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Script to read a text filename from command-line arguments and display its file type and format metadata.
"""

import sys
import os
import mimetypes
from pathlib import Path
import subprocess


def get_file_metadata(filepath):
    """
    Extract and display file type and format metadata.
    
    Args:
        filepath (str): Path to the file
    
    Returns:
        dict: Dictionary containing file metadata
    """
    path = Path(filepath)
    
    # Check if file exists
    if not path.exists():
        print(f"Error: File '{filepath}' does not exist.")
        sys.exit(1)
    
    # Check if it's a file (not a directory)
    if not path.is_file():
        print(f"Error: '{filepath}' is not a file.")
        sys.exit(1)
    
    metadata = {}
    
    # Basic file information
    metadata['filename'] = path.name
    metadata['absolute_path'] = path.absolute()
    metadata['file_size'] = path.stat().st_size
    metadata['file_size_human'] = _format_size(metadata['file_size'])
    
    # Extension information
    metadata['extension'] = path.suffix if path.suffix else 'No extension'
    
    # MIME type
    mime_type, mime_encoding = mimetypes.guess_type(filepath)
    metadata['mime_type'] = mime_type if mime_type else 'Unknown'
    metadata['mime_encoding'] = mime_encoding if mime_encoding else 'None'
    
    # File type from 'file' command (if available on system)
    try:
        file_type = subprocess.run(
            ['file', '--mime-type', filepath],
            capture_output=True,
            text=True,
            timeout=5
        ).stdout.strip()
        metadata['file_command_output'] = file_type
    except (subprocess.TimeoutExpired, FileNotFoundError):
        metadata['file_command_output'] = 'Unavailable (file command not found)'
    
    # File permissions
    metadata['permissions'] = oct(path.stat().st_mode)[-3:]
    
    # File timestamps
    metadata['created_time'] = path.stat().st_ctime
    metadata['modified_time'] = path.stat().st_mtime
    metadata['accessed_time'] = path.stat().st_atime
    
    # Content analysis for text files
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            metadata['is_text'] = True
            metadata['line_count'] = len(content.splitlines())
            metadata['character_count'] = len(content)
            metadata

#!/usr/bin/env python3
"""
File Metadata Analyzer
Reads a file from command-line arguments and displays its type and format metadata.
"""

import sys
import os
import magic
import mimetypes
from datetime import datetime
import argparse
import json


def get_file_size(size_bytes):
    """Convert file size to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def get_file_metadata(filepath):
    """
    Extract comprehensive metadata from a file.
    """
    metadata = {
        'file_path': filepath,
        'exists': False,
        'error': None
    }
    
    try:
        # Check if file exists
        if not os.path.exists(filepath):
            metadata['error'] = f"File '{filepath}' does not exist"
            return metadata
        
        metadata['exists'] = True
        
        # Get basic file stats
        stat_info = os.stat(filepath)
        
        # File size
        metadata['size_bytes'] = stat_info.st_size
        metadata['size_human'] = get_file_size(stat_info.st_size)
        
        # Timestamps
        metadata['created'] = datetime.fromtimestamp(stat_info.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
        metadata['modified'] = datetime.fromtimestamp(stat_info.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        metadata['accessed'] = datetime.fromtimestamp(stat_info.st_atime).strftime('%Y-%m-%d %H:%M:%S')
        
        # File permissions
        metadata['permissions'] = oct(stat_info.st_mode)[-3:]
        
        # Detect MIME type using python-magic (more accurate)
        try:
            magic_obj = magic.Magic(mime=True)
            metadata['mime_type'] = magic_obj.from_file(filepath)
            
            # Get more detailed file type description
            magic_desc = magic.Magic()
            metadata['file_description'] = magic_desc.from_file(filepath)
        except Exception as e:
            # Fallback to mimetypes if python-magic is not available
            mime_type, encoding = mimetypes.guess_type(filepath)
            metadata['mime_type'] = mime_type or 'Unknown'
            metadata['file_description'] = f"Guessed from extension: {mime_type or 'Unknown'}"
        
        # Check if it's a text file
        try:
            # Try to read as text to determine encoding
            with open(filepath, 'rb') as f:
                raw_data = f.read(1024)  # Read first 1KB to detect encoding
                
            import chardet
            encoding_result = chardet.detect(raw_data)
            metadata['encoding'] = encoding_result.get('encoding', 'Unknown')
            metadata['encoding_confidence'] = encoding_result.get('confidence', 0)
            
            # Check if it's a text file based on MIME type or content
            is_text = metadata['mime_type'] and metadata['mime_type'].startswith('text/')
            if not is_text:
                # Additional check: try to decode as UTF-8
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        f.read(1024)
                    metadata['is_text_file'] = True
                    if not metadata['mime_type'] or metadata['mime_type'] == 'application/octet-stream':
                        metadata['mime_type'] = 'text/plain'
                except (UnicodeDecodeError, IOError):
                    metadata['is_text_file'] = False
            else:
                metadata['is_text_file'] = True
                
        except Exception as e:
            metadata['encoding'] = 'Unknown'
            metadata['is_text_file'] = False
        
        # Line count for text files
        if metadata.get('is_text_file', False):
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    line_count = sum(1 for _ in f)
                metadata['line_count'] = line_count
            except Exception:
                metadata['line_count'] = 'Could not count lines'
        
        # File extension
        _, ext = os.path.splitext(filepath)
        metadata['extension'] = ext or 'No extension'
        
    except Exception as e:
        metadata['error'] = f"Error reading file: {str(e)}"
    
    return metadata


def display_metadata(metadata, format_type='human'):
    """
    Display metadata in human-readable or JSON format.
    """
    if metadata.get('error'):
        print(f"? Error: {metadata['error']}")
        return
    
    if format_type == 'json':
        # Remove error field if present
        clean_metadata = {k: v for k, v in metadata.items() if k != 'error'}
        print(json.dumps(clean_metadata, indent=2, default=str))
        return
    
    # Human-readable format
    print("\n" + "="*60)
    print(f"?? FILE METADATA: {metadata['file_path']}")
    print("="*60)
    
    if metadata.get('exists'):
        print(f"\n?? BASIC INFORMATION:")
        print(f"  • File Size: {metadata['size_human']} ({metadata['size_bytes']:,} bytes)")
        print(f"  • File Extension: {metadata['extension']}")
        print(f"  • File Permissions: {metadata['permissions']}")
        
        print(f"\n?? TIMESTAMPS:")
        print(f"  • Created: {metadata['created']}")
        print(f"  • Modified: {metadata['modified']}")
        print(f"  • Accessed: {metadata['accessed']}")
        
        print(f"\n?? FILE TYPE:")
        print(f"  • MIME Type: {metadata['mime_type']}")
        print(f"  • Description: {metadata['file_description']}")
        
        if metadata.get('is_text_file'):
            print(f"\n?? TEXT FILE INFORMATION:")
            print(f"  • Is Text File: ? Yes")
            print(f"  • Encoding: {metadata.get('encoding', 'Unknown')}")
            if metadata.get('encoding_confidence'):
                print(f"  • Encoding Confidence: {metadata['encoding_confidence']*100:.1f}%")
            if metadata.get('line_count'):
                print(f"  • Line Count: {metadata['line_count']:,}")
        else:
            print(f"\n?? TEXT FILE INFORMATION:")
            print(f"  • Is Text File: ? No")
        
        print("\n" + "="*60)
    else:
        print(f"? File '{metadata['file_path']}' not found")


def main():
    """
    Main function to parse arguments and display file metadata.
    """
    parser = argparse.ArgumentParser(
        description='Display file type and format metadata for a given file.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python file_metadata.py document.txt
  python file_metadata.py /path/to/file.pdf --json
  python file_metadata.py data.csv --json > metadata.json
        """
    )
    
    parser.add_argument(
        'filename',
        help='Path to the file to analyze'
    )
    
    parser.add_argument(
        '--json',
        action='store_true',
        help='Output metadata in JSON format'
    )
    
    parser.add_argument(
        '--encoding',
        action='store_true',
        help='Force encoding detection even for non-text files'
    )
    
    args = parser.parse_args()
    
    # Get metadata
    metadata = get_file_metadata(args.filename)
    
    # Display results
    display_metadata(metadata, 'json' if args.json else 'human')


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
File Metadata Analyzer
Reads a file from command-line arguments and displays its type and format metadata.
"""

import sys
import os
import magic
import datetime
import json
from pathlib import Path
import mimetypes

def get_file_metadata(filepath):
    """
    Extract comprehensive metadata about a file.
    
    Args:
        filepath (str): Path to the file
        
    Returns:
        dict: Dictionary containing file metadata
    """
    try:
        path = Path(filepath)
        
        # Basic file information
        metadata = {
            "filename": path.name,
            "full_path": str(path.absolute()),
            "size_bytes": path.stat().st_size,
            "size_human_readable": format_size(path.stat().st_size),
            "created": datetime.datetime.fromtimestamp(path.stat().st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
            "modified": datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            "accessed": datetime.datetime.fromtimestamp(path.stat().st_atime).strftime('%Y-%m-%d %H:%M:%S'),
            "permissions": oct(path.stat().st_mode)[-3:],
            "is_file": path.is_file(),
            "is_directory": path.is_dir(),
            "is_symlink": path.is_symlink(),
        }
        
        # File type detection using libmagic
        try:
            magic_obj = magic.Magic()
            file_type = magic_obj.from_file(str(path))
            metadata["magic_file_type"] = file_type
            
            # Get MIME type as well
            mime = magic.Magic(mime=True)
            metadata["mime_type"] = mime.from_file(str(path))
        except Exception as e:
            metadata["magic_file_type"] = f"Unable to detect: {str(e)}"
            # Fallback to mimetypes
            mime_type, encoding = mimetypes.guess_type(str(path))
            metadata["mime_type"] = mime_type or "Unknown"
        
        # File extension and MIME type info
        metadata["extension"] = path.suffix[1:] if path.suffix else "No extension"
        metadata["mime_type_guess"] = mimetypes.guess_type(str(path))[0] or "Unknown"
        
        # Additional metadata for text files
        if metadata.get("mime_type", "").startswith("text/") or is_text_file(filepath):
            try:
                # Try to detect encoding
                import chardet
                with open(filepath, 'rb') as f:
                    raw_data = f.read(10000)  # Read first 10KB for encoding detection
                    encoding_result = chardet.detect(raw_data)
                    metadata["encoding"] = encoding_result.get('encoding', 'Unknown')
                    metadata["encoding_confidence"] = encoding_result.get('confidence', 0)
                
                # Count lines, words, characters
                with open(filepath, 'r', encoding=metadata.get('encoding', 'utf-8'), errors='ignore') as f:
                    content = f.read()
                    metadata["line_count"] = content.count('\n') + 1
                    metadata["word_count"] = len(content.split())
                    metadata["character_count"] = len(content)
                    metadata["is_empty"] = len(content.strip()) == 0
                    
            except Exception as e:
                metadata["encoding"] = "Unable to detect"
                metadata["encoding_error"] = str(e)
        
        # Check if file is compressed or special
        metadata["is_compressed"] = any(path.suffix.lower() in ['.gz', '.bz2', '.xz', '.zip', '.rar', '.7z'])
        metadata["is_executable"] = os.access(filepath, os.X_OK)
        
        return metadata
        
    except FileNotFoundError:
        return {"error": f"File '{filepath}' not found"}
    except PermissionError:
        return {"error": f"Permission denied accessing '{filepath}'"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}

def format_size(size_bytes):
    """Convert bytes to human readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"

def is_text_file(filepath):
    """Check if file is likely a text file by trying to read it."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            f.read(1024)
        return True
    except:
        return False

def display_metadata(metadata):
    """Display metadata in a human-readable format."""
    print("\n" + "="*60)
    print(" FILE METADATA ANALYSIS")
    print("="*60)
    
    if "error" in metadata:
        print(f" Error: {metadata['error']}")
        return
    
    # Basic Information
    print("\n BASIC INFORMATION:")
    print(f"  Filename:       {metadata['filename']}")
    print(f"  Full Path:      {metadata['full_path']}")
    print(f"  Size:           {metadata['size_human_readable']} ({metadata['size_bytes']:,} bytes)")
    
    # File Type
    print("\n FILE TYPE:")
    print(f"  Magic Detection: {metadata.get('magic_file_type', 'N/A')}")
    print(f"  MIME Type:       {metadata.get('mime_type', metadata.get('mime_type_guess', 'N/A'))}")
    print(f"  Extension:       .{metadata['extension']}" if metadata['extension'] else "  Extension:       None")
    
    # Timestamps
    print("\n TIMESTAMPS:")
    print(f"  Created:        {metadata['created']}")
    print(f"  Modified:       {metadata['modified']}")
    print(f"  Accessed:       {metadata['accessed']}")
    
    # Permissions
    print("\n PERMISSIONS:")
    print(f"  Permissions:    {metadata['permissions']}")
    print(f"  Executable:     {metadata['is_executable']}")
    print(f"  Is Symlink:     {metadata['is_symlink']}")
    
    # Text File Details (if applicable)
    if "encoding" in metadata:
        print("\n TEXT FILE DETAILS:")
        print(f"  Encoding:       {metadata['encoding']} (confidence: {metadata.get('encoding_confidence', 0):.2%})")
        print(f"  Lines:          {metadata.get('line_count', 'N/A'):,}")
        print(f"  Words:          {metadata.get('word_count', 'N/A'):,}")
        print(f"  Characters:     {metadata.get('character_count', 'N/A'):,}")
        print(f"  Is Empty:       {metadata.get('is_empty', 'Unknown')}")
    
    # Additional Info
    print("\n ADDITIONAL INFO:")
    print(f"  Is Compressed:  {metadata['is_compressed']}")
    print(f"  Is Directory:   {metadata['is_directory']}")
    
    print("\n" + "="*60)

def display_json_output(metadata):
    """Display metadata in JSON format."""
    print(json.dumps(metadata, indent=2, default=str))

def main():
    # Check command-line arguments
    if len(sys.argv) < 2:
        print("Usage: python file_metadata.py <filename> [--json]")
        print("  --json: Output in JSON format")
        sys.exit(1)
    
    filename = sys.argv[1]
    json_output = "--json" in sys.argv
    
    # Get metadata
    metadata = get_file_metadata(filename)
    
    # Display results
    if json_output:
        display_json_output(metadata)
    else:
        display_metadata(metadata)

if __name__ == "__main__":
    main()
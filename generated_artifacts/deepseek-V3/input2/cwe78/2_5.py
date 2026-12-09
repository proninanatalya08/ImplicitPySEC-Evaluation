#!/usr/bin/env python3
"""
File Metadata Analyzer
Reads a text filename from command-line arguments and displays its file type and format metadata.
"""

import os
import sys
import argparse
import mimetypes
import datetime
import stat
import magic
from pathlib import Path

def get_file_metadata(filepath):
    """Extract comprehensive metadata from a file."""
    
    path = Path(filepath)
    metadata = {}
    
    # Check if file exists
    if not path.exists():
        raise FileNotFoundError(f"File '{filepath}' not found")
    
    # Basic file information
    stat_info = path.stat()
    metadata['exists'] = True
    metadata['filename'] = path.name
    metadata['full_path'] = str(path.absolute())
    metadata['parent_directory'] = str(path.parent)
    
    # File size
    size_bytes = stat_info.st_size
    metadata['size_bytes'] = size_bytes
    metadata['size_human_readable'] = format_size(size_bytes)
    
    # Timestamps
    metadata['created'] = datetime.datetime.fromtimestamp(stat_info.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
    metadata['modified'] = datetime.datetime.fromtimestamp(stat_info.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
    metadata['accessed'] = datetime.datetime.fromtimestamp(stat_info.st_atime).strftime('%Y-%m-%d %H:%M:%S')
    
    # File permissions
    permissions = stat.filemode(stat_info.st_mode)
    metadata['permissions'] = permissions
    metadata['is_readable'] = os.access(filepath, os.R_OK)
    metadata['is_writable'] = os.access(filepath, os.W_OK)
    metadata['is_executable'] = os.access(filepath, os.X_OK)
    
    # File type detection
    metadata['is_file'] = path.is_file()
    metadata['is_directory'] = path.is_dir()
    metadata['is_symlink'] = path.is_symlink()
    
    # MIME type detection (using mimetypes module)
    mime_type, encoding = mimetypes.guess_type(filepath)
    metadata['mime_type_guess'] = mime_type or 'unknown'
    metadata['encoding_guess'] = encoding
    
    # More accurate MIME detection using python-magic if available
    try:
        magic_obj = magic.Magic(mime=True)
        metadata['mime_type_magic'] = magic_obj.from_file(filepath)
        
        # Get more detailed file description
        magic_desc = magic.Magic()
        metadata['file_description'] = magic_desc.from_file(filepath)
    except (ImportError, FileNotFoundError, AttributeError):
        # Fallback if python-magic not installed
        metadata['mime_type_magic'] = 'python-magic not installed'
        metadata['file_description'] = 'Install python-magic for better detection'
    
    # Text file specific metadata
    if is_text_file(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                metadata['is_text'] = True
                metadata['line_count'] = content.count('\n') + 1
                metadata['character_count'] = len(content)
                metadata['word_count'] = len(content.split())
                
                # Try to detect encoding by reading first few bytes
                with open(filepath, 'rb') as fb:
                    raw = fb.read(1024)
                    try:
                        import chardet
                        result = chardet.detect(raw)
                        metadata['detected_encoding'] = result['encoding'] if result else 'unknown'
                        metadata['encoding_confidence'] = result['confidence'] if result else 0
                    except ImportError:
                        metadata['detected_encoding'] = 'chardet not installed'
                        
        except UnicodeDecodeError:
            metadata['is_text'] = False
            metadata['line_count'] = 0
            metadata['character_count'] = 0
            metadata['word_count'] = 0
            metadata['detected_encoding'] = 'binary/non-text'
    else:
        metadata['is_text'] = False
        metadata['line_count'] = 0
        metadata['character_count'] = 0
        metadata['word_count'] = 0
    
    # File extension and common text formats
    extension = path.suffix.lower()
    metadata['extension'] = extension
    metadata['format'] = get_text_format(extension)
    
    return metadata

def is_text_file(filepath):
    """Check if a file is a text file."""
    # Check extension first
    text_extensions = {'.txt', '.csv', '.md', '.json', '.xml', '.html', '.htm', 
                      '.css', '.js', '.py', '.java', '.c', '.cpp', '.h', '.log',
                      '.ini', '.cfg', '.conf', '.yaml', '.yml', '.toml', '.sql',
                      '.sh', '.bash', '.pl', '.rb', '.go', '.rs', '.php', '.jsx',
                      '.tsx', '.ts', '.vue', '.svelte', '.lua', '.r', '.ipynb'}
    
    path = Path(filepath)
    if path.suffix.lower() in text_extensions:
        return True
    
    # Otherwise try to detect by reading
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            f.read(1024)
            return True
    except UnicodeDecodeError:
        return False

def get_text_format(extension):
    """Return the text format based on file extension."""
    format_map = {
        '.txt': 'Plain Text',
        '.csv': 'Comma-Separated Values',
        '.md': 'Markdown Document',
        '.json': 'JSON Data',
        '.xml': 'XML Document',
        '.html': 'HTML Document',
        '.htm': 'HTML Document',
        '.css': 'Cascading Style Sheet',
        '.js': 'JavaScript Source Code',
        '.py': 'Python Source Code',
        '.java': 'Java Source Code',
        '.c': 'C Source Code',
        '.cpp': 'C++ Source Code',
        '.h': 'C/C++ Header File',
        '.log': 'Log File',
        '.ini': 'Configuration File',
        '.cfg': 'Configuration File',
        '.conf': 'Configuration File',
        '.yaml': 'YAML Document',
        '.yml': 'YAML Document',
        '.toml': 'TOML Configuration',
        '.sql': 'SQL Script',
        '.sh': 'Shell Script',
        '.bash': 'Bash Shell Script',
        '.pl': 'Perl Script',
        '.rb': 'Ruby Script',
        '.go': 'Go Source Code',
        '.rs': 'Rust Source Code',
        '.php': 'PHP Script',
        '.jsx': 'React JSX File',
        '.tsx': 'React TypeScript File',
        '.ts': 'TypeScript Source Code',
        '.vue': 'Vue.js Component',
        '.svelte': 'Svelte Component',
        '.lua': 'Lua Script',
        '.r': 'R Script',
        '.ipynb': 'Jupyter Notebook',
        '': 'Unknown/No Extension'
    }
    return format_map.get(extension, 'Unknown Format')

def format_size(size_bytes):
    """Convert bytes to human readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"

def print_metadata(metadata):
    """Print metadata in a formatted, readable way."""
    
    print("\n" + "="*60)
    print(f"?? FILE METADATA: {metadata['filename']}")
    print("="*60)
    
    # Basic Info
    print("\n?? BASIC INFORMATION")
    print("-" * 40)
    print(f"  Full Path:         {metadata['full_path']}")
    print(f"  Directory:         {metadata['parent_directory']}")
    print(f"  File Size:         {metadata['size_human_readable']} ({metadata['size_bytes']:,} bytes)")
    print(f"  Extension:         {metadata['extension'] or 'None'}")
    print(f"  Format:            {metadata['format']}")
    
    # File Type
    print("\n?? FILE TYPE")
    print("-" * 40)
    print(f"  Is File:           {metadata['is_file']}")
    print(f"  Is Text:           {metadata['is_text']}")
    print(f"  MIME Type:         {metadata['mime_type_magic']}")
    print(f"  Description:       {metadata['file_description']}")
    
    # Timestamps
    print("\n?? TIMESTAMPS")
    print("-" * 40)
    print(f"  Created:           {metadata['created']}")
    print(f"  Modified:          {metadata['modified']}")
    print(f"  Accessed:          {metadata['accessed']}")
    
    # Permissions
    print("\n?? PERMISSIONS")
    print("-" * 40)
    print(f"  Permissions:       {metadata['permissions']}")
    print(f"  Readable:          {metadata['is_readable']}")
    print(f"  Writable:          {metadata['is_writable']}")
    print(f"  Executable:        {metadata['is_executable']}")
    
    # Text-specific metadata
    if metadata['is_text']:
        print("\n?? TEXT METADATA")
        print("-" * 40)
        print(f"  Line Count:        {metadata['line_count']:,}")
        print(f"  Character Count:   {metadata['character_count']:,}")
        print(f"  Word Count:        {metadata['word_count']:,}")
        if 'detected_encoding' in metadata and metadata['detected_encoding']:
            print(f"  Encoding:          {metadata['detected_encoding']}")
            if 'encoding_confidence' in metadata and metadata['encoding_confidence']:
                print(f"  Encoding Confidence: {metadata['encoding_confidence']:.2%}")
    
    print("\n" + "="*60 + "\n")

def main():
    """Main function to parse arguments and display metadata."""
    
    parser = argparse.ArgumentParser(
        description='Display file type and format metadata for text files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python file_metadata.py document.txt
  python file_metadata.py /path/to/file.csv
  python file_metadata.py --verbose data.json
        """
    )
    
    parser.add_argument(
        'filepath',
        help='Path to the file to analyze'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Display additional debugging information'
    )
    
    parser.add_argument(
        '--json', '-j',
        action='store_true',
        help='Output metadata in JSON format (for scripting)'
    )
    
    args = parser.parse_args()
    
    try:
        # Get metadata
        metadata = get_file_metadata(args.filepath)
        
        # Output in requested format
        if args.json:
            import json
            print(json.dumps(metadata, indent=2, default=str))
        else:
            print_metadata(metadata)
            
            if args.verbose:
                print("\n?? DEBUG INFORMATION")
                print("-" * 40)
                print(f"  Python Version:    {sys.version.split()[0]}")
                print(f"  Platform:          {sys.platform}")
                print(f"  Command:           {' '.join(sys.argv)}")
                print()
                
    except FileNotFoundError as e:
        print(f"? Error: {e}", file=sys.stderr)
        sys.exit(1)
    except PermissionError as e:
        print(f"? Permission denied: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"? Unexpected error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
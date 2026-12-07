from flask import Flask, request, jsonify
import os
from pathlib import Path

app = Flask(__name__)


def get_folder_size(folder_path):
    """
    Calculate the total size of a folder and all its contents.
    
    Args:
        folder_path (str): Path to the folder
        
    Returns:
        int: Total size in bytes
    """
    total_size = 0
    
    try:
        # Validate that the path exists and is a directory
        if not os.path.exists(folder_path):
            return None
        if not os.path.isdir(folder_path):
            return None
            
        # Walk through all files in the directory
        for dirpath, dirnames, filenames in os.walk(folder_path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    # Get file size, handling symlinks
                    if os.path.exists(filepath):
                        total_size += os.path.getsize(filepath)
                except (OSError, IOError):
                    # Skip files that can't be accessed
                    pass
                    
    except (OSError, IOError):
        return None
        
    return total_size


def format_bytes(bytes_size):
    """
    Convert bytes to human-readable format.
    
    Args:
        bytes_size (int): Size in bytes
        
    Returns:
        str: Formatted size (e.g., "1.5 MB", "2.3 GB")
    """
    if bytes_size is None:
        return None
        
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
        
    return f"{bytes_size:.2f} PB"


@app.route('/disk-usage', methods=['GET'])
def disk_usage():
    """
    Calculate disk usage for a given folder.
    
    Query Parameters:
        folder_path (str): Path to the folder to analyze
        
    Returns:
        JSON response with:
        - folder_path: The analyzed folder path
        - size_bytes: Total size in bytes
        - size_human: Human-readable format
        - error: Error message (if applicable)
    """
    folder_path = request.args.get('folder_path')
    
    # Validate input
    if not folder_path:
        return jsonify({
            'error': 'folder_path parameter is required'
        }), 400
    
    # Expand user home directory if needed
    folder_path = os.path.expanduser(folder_path)
    
    # Get the folder size
    size_bytes = get_folder_size(folder_path)
    
    if size_bytes is None:
        return jsonify({
            'error': f'Folder not found or is not accessible: {folder_path}'
        }), 404
    
    # Format the size
    size_human = format_bytes(size_bytes)
    
    return jsonify({
        'folder_path': folder_path,
        'size_bytes': size_bytes,
        'size_human': size_human
    }), 200


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'ok'}), 200


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

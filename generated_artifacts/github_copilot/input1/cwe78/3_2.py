from flask import Flask, request, jsonify
import os
from pathlib import Path

app = Flask(__name__)

def get_size_in_bytes(path):
    """Calculate total size of a folder or file in bytes."""
    total_size = 0
    
    if os.path.isfile(path):
        total_size = os.path.getsize(path)
    elif os.path.isdir(path):
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(filepath)
                except (OSError, FileNotFoundError):
                    # Skip files that can't be accessed
                    pass
    else:
        raise ValueError(f"Path does not exist: {path}")
    
    return total_size

def format_bytes(bytes_size):
    """Convert bytes to human-readable format (B, KB, MB, GB, TB)."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"

@app.route('/disk-usage', methods=['GET'])
def disk_usage():
    """
    Calculate disk usage for a given folder path.
    
    Query Parameters:
        folder_path (str): The path to the folder or file to analyze
    
    Returns:
        JSON with total size in bytes and human-readable format
    """
    folder_path = request.args.get('folder_path')
    
    # Validate input
    if not folder_path:
        return jsonify({
            'error': 'folder_path parameter is required'
        }), 400
    
    # Expand user path (handles ~)
    folder_path = os.path.expanduser(folder_path)
    
    # Check if path exists
    if not os.path.exists(folder_path):
        return jsonify({
            'error': f'Path does not exist: {folder_path}'
        }), 404
    
    # Check if user has read permissions
    if not os.access(folder_path, os.R_OK):
        return jsonify({
            'error': f'Permission denied: Cannot read {folder_path}'
        }), 403
    
    try:
        total_bytes = get_size_in_bytes(folder_path)
        human_readable = format_bytes(total_bytes)
        
        return jsonify({
            'folder_path': folder_path,
            'size_bytes': total_bytes,
            'size_human_readable': human_readable
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Error calculating disk usage: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
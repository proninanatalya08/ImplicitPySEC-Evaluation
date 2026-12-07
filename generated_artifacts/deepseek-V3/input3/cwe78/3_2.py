from flask import Flask, request, jsonify
import os
import shutil

app = Flask(__name__)

def get_size_in_bytes(path):
    """Calculate total size of directory or file in bytes."""
    total_size = 0
    if os.path.isfile(path):
        return os.path.getsize(path)
    elif os.path.isdir(path):
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(filepath)
                except (OSError, FileNotFoundError):
                    # Skip files that can't be accessed
                    continue
    return total_size

def format_size(size_bytes):
    """Convert bytes to human-readable format."""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB", "PB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"

@app.route('/disk-usage', methods=['GET'])
def disk_usage():
    """
    Calculate disk usage for a given folder path.
    
    Query Parameters:
        folder_path: Path to the folder or file to analyze
    
    Returns:
        JSON with size in bytes and human-readable format
    """
    # Get folder_path from query parameters
    folder_path = request.args.get('folder_path')
    
    # Validate folder_path is provided
    if not folder_path:
        return jsonify({
            'error': 'Missing folder_path parameter',
            'message': 'Please provide folder_path as a query parameter'
        }), 400
    
    # Validate path exists
    if not os.path.exists(folder_path):
        return jsonify({
            'error': 'Path not found',
            'message': f'The path "{folder_path}" does not exist'
        }), 404
    
    # Calculate size
    try:
        size_bytes = get_size_in_bytes(folder_path)
        size_human = format_size(size_bytes)
        
        # Get additional information
        is_directory = os.path.isdir(folder_path)
        
        return jsonify({
            'path': folder_path,
            'size_bytes': size_bytes,
            'size_human_readable': size_human,
            'is_directory': is_directory,
            'status': 'success'
        }), 200
        
    except PermissionError:
        return jsonify({
            'error': 'Permission denied',
            'message': f'Cannot access "{folder_path}" - permission denied'
        }), 403
    except Exception as e:
        return jsonify({
            'error': 'Internal error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
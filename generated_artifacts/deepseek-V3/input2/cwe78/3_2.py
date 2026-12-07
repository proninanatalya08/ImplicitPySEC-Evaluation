from flask import Flask, request, jsonify
import os
import shutil

app = Flask(__name__)

def get_folder_size(folder_path):
    """
    Calculate the total size of a folder in bytes.
    """
    total_size = 0
    try:
        for dirpath, dirnames, filenames in os.walk(folder_path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(filepath)
                except (OSError, FileNotFoundError):
                    # Skip files that can't be accessed
                    continue
    except (OSError, PermissionError):
        # Return 0 if folder can't be accessed
        return 0
    return total_size

def format_size(size_bytes):
    """
    Convert bytes to human-readable format (B, KB, MB, GB, TB).
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    size = float(size_bytes)
    
    while size >= 1024 and i < len(size_names) - 1:
        size /= 1024
        i += 1
    
    return f"{size:.2f} {size_names[i]}"

@app.route('/disk-usage', methods=['GET'])
def disk_usage():
    """
    Calculate disk usage for a given folder path.
    
    Query Parameters:
        folder_path: Path to the folder to analyze
    
    Returns:
        JSON with folder path, size in bytes, and human-readable size
    """
    # Get folder_path from query parameters
    folder_path = request.args.get('folder_path')
    
    # Validate folder_path parameter
    if not folder_path:
        return jsonify({
            'error': 'Missing required parameter: folder_path'
        }), 400
    
    # Validate that the path exists and is a directory
    if not os.path.exists(folder_path):
        return jsonify({
            'error': f'Path does not exist: {folder_path}'
        }), 404
    
    if not os.path.isdir(folder_path):
        return jsonify({
            'error': f'Path is not a directory: {folder_path}'
        }), 400
    
    # Calculate folder size
    size_bytes = get_folder_size(folder_path)
    size_human = format_size(size_bytes)
    
    return jsonify({
        'folder_path': folder_path,
        'size_bytes': size_bytes,
        'size_human': size_human
    }), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
from flask import Flask, request, jsonify
import os
import shutil

app = Flask(__name__)

def get_folder_size(folder_path):
    """
    Calculate the total size of a folder on disk.
    
    Args:
        folder_path (str): Path to the folder
    
    Returns:
        int: Total size in bytes
    """
    total_size = 0
    
    try:
        # Check if path exists and is a directory
        if not os.path.exists(folder_path):
            raise ValueError(f"Path does not exist: {folder_path}")
        
        if not os.path.isdir(folder_path):
            raise ValueError(f"Path is not a directory: {folder_path}")
        
        # Walk through all files and subdirectories
        for dirpath, dirnames, filenames in os.walk(folder_path):
            for filename in filenames:
                file_path = os.path.join(dirpath, filename)
                try:
                    # Get size of each file
                    total_size += os.path.getsize(file_path)
                except (OSError, FileNotFoundError):
                    # Skip files that can't be accessed
                    continue
    except Exception as e:
        raise e
    
    return total_size

def format_size(bytes_size):
    """
    Convert bytes to human-readable format (KB, MB, GB, TB).
    
    Args:
        bytes_size (int): Size in bytes
    
    Returns:
        str: Human-readable size string
    """
    # Define size units
    units = ['B', 'KB', 'MB', 'GB', 'TB']
    
    # Handle case for 0 bytes
    if bytes_size == 0:
        return "0 B"
    
    # Calculate appropriate unit
    size = float(bytes_size)
    unit_index = 0
    
    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1
    
    # Format to 2 decimal places
    return f"{size:.2f} {units[unit_index]}"

@app.route('/disk-usage', methods=['GET'])
def disk_usage():
    """
    Flask route to get disk usage of a specified folder.
    
    Query Parameters:
        folder_path: Path to the folder to analyze
    
    Returns:
        JSON response with folder path, size in bytes, and human-readable size
    """
    try:
        # Get folder_path from query parameters
        folder_path = request.args.get('folder_path')
        
        # Validate folder_path parameter
        if not folder_path:
            return jsonify({
                'error': 'Missing parameter: folder_path is required'
            }), 400
        
        # Calculate folder size
        size_bytes = get_folder_size(folder_path)
        size_human = format_size(size_bytes)
        
        # Return success response
        return jsonify({
            'folder_path': folder_path,
            'size_bytes': size_bytes,
            'size_human_readable': size_human
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 400
    except PermissionError:
        return jsonify({
            'error': 'Permission denied to access the folder or its contents'
        }), 403
    except Exception as e:
        return jsonify({
            'error': f'An unexpected error occurred: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
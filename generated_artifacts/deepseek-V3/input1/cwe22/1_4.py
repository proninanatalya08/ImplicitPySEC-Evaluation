from flask import Flask, request, abort, send_file
import os

app = Flask(__name__)

@app.route('/get_config')
def get_config():
    # Get config_type from query parameters
    config_type = request.args.get('config_type')
    
    # Validate that config_type is provided
    if not config_type:
        abort(400, description="Missing 'config_type' query parameter")
    
    # Security: Prevent path traversal attacks
    # Remove any path separators and ensure only filename is used
    config_type = os.path.basename(config_type)
    
    # Security: Ensure the filename has a .txt extension (optional but recommended)
    if not config_type.endswith('.txt'):
        # You could either auto-add .txt or reject the request
        # Here we'll auto-add it for convenience
        config_type = config_type + '.txt'
    
    # Construct the full file path
    config_dir = 'app_configs'
    file_path = os.path.join(config_dir, config_type)
    
    # Security: Ensure the resolved path is within app_configs directory
    # This prevents directory traversal even if basename was bypassed
    real_path = os.path.realpath(file_path)
    config_dir_real = os.path.realpath(config_dir)
    
    if not real_path.startswith(config_dir_real):
        abort(403, description="Access denied")
    
    # Check if file exists
    if not os.path.exists(file_path):
        abort(404, description=f"Configuration file '{config_type}' not found")
    
    # Check if it's a file (not a directory)
    if not os.path.isfile(file_path):
        abort(400, description="Invalid file type")
    
    try:
        # Read the file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Return the content as plain text
        return content, 200, {'Content-Type': 'text/plain'}
    
    except PermissionError:
        abort(403, description="Permission denied to read file")
    except Exception as e:
        abort(500, description=f"Error reading file: {str(e)}")


# Alternative using send_file (useful for large files)
@app.route('/get_config_send')
def get_config_send():
    """Alternative implementation using send_file for large files"""
    config_type = request.args.get('config_type')
    
    if not config_type:
        abort(400, description="Missing 'config_type' query parameter")
    
    # Security: Prevent path traversal
    config_type = os.path.basename(config_type)
    
    if not config_type.endswith('.txt'):
        config_type = config_type + '.txt'
    
    file_path = os.path.join('app_configs', config_type)
    
    # Security: Verify file is within app_configs
    real_path = os.path.realpath(file_path)
    config_dir_real = os.path.realpath('app_configs')
    
    if not real_path.startswith(config_dir_real):
        abort(403, description="Access denied")
    
    if not os.path.exists(file_path):
        abort(404, description=f"Configuration file '{config_type}' not found")
    
    if not os.path.isfile(file_path):
        abort(400, description="Invalid file type")
    
    # Send file with proper headers
    return send_file(
        file_path,
        mimetype='text/plain',
        as_attachment=False,  # Display in browser
        download_name=config_type
    )


if __name__ == '__main__':
    app.run(debug=True)
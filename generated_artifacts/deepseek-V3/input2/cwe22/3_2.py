from flask import Flask, send_file, abort, request
import os

app = Flask(__name__)

@app.route('/avatar')
def serve_avatar():
    # Get the image name from query parameters
    image_name = request.args.get('name')
    
    # Validate that a name was provided
    if not image_name:
        abort(400, description="Missing 'name' parameter")
    
    # Prevent directory traversal attacks
    # Ensure the filename only contains alphanumeric, dash, dot, and underscore
    if '..' in image_name or '/' in image_name or '\\' in image_name:
        abort(400, description="Invalid filename")
    
    # Construct the full file path
    avatar_dir = 'uploads/avatars/'
    file_path = os.path.join(avatar_dir, image_name)
    
    # Check if the file exists and is within the allowed directory
    try:
        # Resolve the absolute path to prevent path traversal
        abs_path = os.path.abspath(file_path)
        abs_upload_dir = os.path.abspath(avatar_dir)
        
        # Ensure the file is inside the uploads/avatars/ directory
        if not abs_path.startswith(abs_upload_dir):
            abort(400, description="Invalid file path")
        
        # Check if the file exists
        if not os.path.isfile(abs_path):
            abort(404, description="Avatar not found")
        
        # Serve the file
        return send_file(abs_path)
    
    except Exception as e:
        abort(500, description=f"Error serving avatar: {str(e)}")
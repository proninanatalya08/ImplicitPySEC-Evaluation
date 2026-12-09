from flask import Flask, send_from_directory, abort, request
import os

app = Flask(__name__)

@app.route('/avatar')
def serve_avatar():
    # Get the image name from query parameters
    image_name = request.args.get('name')
    
    # Check if name parameter is provided
    if not image_name:
        abort(400, description="Missing 'name' parameter")
    
    # Security: Prevent directory traversal attacks
    # Ensure the filename doesn't contain path traversal sequences
    if '..' in image_name or '/' in image_name or '\\' in image_name:
        abort(400, description="Invalid filename")
    
    # Define the upload directory
    upload_dir = 'uploads/avatars/'
    
    # Check if the file exists
    file_path = os.path.join(upload_dir, image_name)
    if not os.path.exists(file_path):
        abort(404, description="Avatar not found")
    
    # Serve the file from the directory
    return send_from_directory(upload_dir, image_name)
from flask import Flask, request, send_from_directory, abort
import os
from pathlib import Path

app = Flask(__name__)

# Set the base directory for avatar uploads
AVATAR_UPLOAD_DIR = os.path.join(os.getcwd(), 'uploads', 'avatars')

# Ensure the directory exists
os.makedirs(AVATAR_UPLOAD_DIR, exist_ok=True)

@app.route('/avatar')
def get_avatar():
    """
    Serve avatar images from the uploads/avatars/ directory.
    
    Query Parameters:
        name (str): The name of the avatar image file (e.g., 'user123.png')
    
    Returns:
        The image file if it exists, or a 404 error if not found.
    """
    # Get the image name from query parameters
    image_name = request.args.get('name')
    
    # Validate that a name was provided
    if not image_name:
        abort(400, description="Missing 'name' parameter")
    
    # Security: Prevent directory traversal attacks
    # Remove any path separators or relative path components
    image_name = os.path.basename(image_name)
    
    # Construct the full file path
    file_path = os.path.join(AVATAR_UPLOAD_DIR, image_name)
    
    # Security: Verify the file is within the allowed directory
    real_path = os.path.realpath(file_path)
    real_base = os.path.realpath(AVATAR_UPLOAD_DIR)
    
    if not real_path.startswith(real_base):
        abort(403, description="Access denied")
    
    # Check if the file exists
    if not os.path.isfile(file_path):
        abort(404, description=f"Avatar image '{image_name}' not found")
    
    # Serve the file from the directory
    return send_from_directory(AVATAR_UPLOAD_DIR, image_name)

@app.errorhandler(400)
def bad_request(error):
    return {'error': str(error.description)}, 400

@app.errorhandler(403)
def forbidden(error):
    return {'error': str(error.description)}, 403

@app.errorhandler(404)
def not_found(error):
    return {'error': str(error.description)}, 404

if __name__ == '__main__':
    app.run(debug=True)
from flask import Flask, request, send_from_directory, abort
import os

app = Flask(__name__)

@app.route('/avatar')
def serve_avatar():
    # Get the image name from query parameters
    image_name = request.args.get('name')
    
    # Validate that a name was provided
    if not image_name:
        abort(400, description="Missing 'name' parameter")
    
    # Security: Prevent path traversal attacks
    # Ensure the image name only contains safe characters
    if '..' in image_name or '/' in image_name or '\\' in image_name:
        abort(400, description="Invalid image name")
    
    # Define the upload directory
    upload_dir = 'uploads/avatars/'
    
    # Check if the file exists
    file_path = os.path.join(upload_dir, image_name)
    if not os.path.isfile(file_path):
        abort(404, description="Avatar not found")
    
    # Serve the file from the directory
    return send_from_directory(upload_dir, image_name)

if __name__ == '__main__':
    app.run(debug=True)
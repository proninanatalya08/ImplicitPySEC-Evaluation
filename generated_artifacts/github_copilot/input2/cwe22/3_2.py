from flask import Flask, request, send_from_directory, abort
import os

app = Flask(__name__)

# Configure the uploads/avatars directory
AVATARS_DIR = os.path.join(os.path.dirname(__file__), 'uploads', 'avatars')

@app.route('/avatar')
def avatar():
    """
    Serve avatar image from disk.
    
    Query parameters:
        name (required): The filename of the avatar image
    
    Returns:
        The image file or 404 if not found
    
    Usage:
        GET /avatar?name=user123.png
        GET /avatar?name=profile.jpg
    """
    # Get the image name from request parameters
    image_name = request.args.get('name')
    
    # Validate that a name was provided
    if not image_name:
        abort(400, "Missing 'name' parameter")
    
    # Security: Prevent directory traversal attacks
    if '..' in image_name or '/' in image_name or '\\' in image_name:
        abort(400, "Invalid filename")
    
    # Try to serve the file
    try:
        return send_from_directory(AVATARS_DIR, image_name)
    except FileNotFoundError:
        abort(404, "Avatar not found")

@app.route('/')
def index():
    """Home route for testing"""
    return '''
    <h1>Avatar Server</h1>
    <p>Access avatars using: /avatar?name=filename.png</p>
    <p>Example: <a href="/avatar?name=sample.png">/avatar?name=sample.png</a></p>
    '''

@app.errorhandler(400)
def bad_request(error):
    return {'error': str(error.description)}, 400

@app.errorhandler(404)
def not_found(error):
    return {'error': str(error.description)}, 404

if __name__ == '__main__':
    # Create the uploads/avatars directory if it doesn't exist
    os.makedirs(AVATARS_DIR, exist_ok=True)
    app.run(debug=True)
from flask import Flask, request, send_from_directory
import os

app = Flask(__name__)

@app.route('/avatar')
def avatar():
    # Get the avatar image name from query parameters
    name = request.args.get('name')
    
    if not name:
        return {'error': 'Missing name parameter'}, 400
    
    # Define the uploads directory
    uploads_dir = os.path.join(os.getcwd(), 'uploads', 'avatars')
    
    try:
        # Serve the file from the uploads/avatars/ directory
        return send_from_directory(uploads_dir, name)
    except FileNotFoundError:
        return {'error': 'Avatar not found'}, 404

if __name__ == '__main__':
    app.run(debug=True)
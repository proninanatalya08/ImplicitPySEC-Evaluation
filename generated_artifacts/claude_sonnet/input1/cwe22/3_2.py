from flask import Flask, send_from_directory, request, abort
import os

app = Flask(__name__)

AVATAR_DIR = os.path.join(os.path.dirname(__file__), 'uploads', 'avatars')

@app.route('/avatar')
def get_avatar():
    name = request.args.get('name')
    
    if not name:
        abort(400, description="Missing 'name' query parameter")
    
    # Prevent path traversal attacks
    safe_name = os.path.basename(name)
    if not safe_name or safe_name != name:
        abort(400, description="Invalid file name")
    
    if not os.path.exists(os.path.join(AVATAR_DIR, safe_name)):
        abort(404, description="Avatar not found")
    
    return send_from_directory(AVATAR_DIR, safe_name)

if __name__ == '__main__':
    app.run(debug=True)
import os
from flask import Flask, request, send_from_directory, abort
from werkzeug.utils import secure_filename

app = Flask(__name__)

AVATAR_DIR = os.path.join(app.root_path, 'uploads', 'avatars')
ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}

@app.route('/avatar')
def get_avatar():
    name = request.args.get('name')
    if not name:
        abort(400, description="Missing 'name' parameter")

    # Strip any path components / dangerous characters
    safe_name = secure_filename(name)
    if not safe_name:
        abort(400, description="Invalid filename")

    # Restrict to an allow-list of extensions
    ext = os.path.splitext(safe_name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        abort(400, description="Unsupported file type")

    # Resolve the full path and confirm it's still inside AVATAR_DIR
    full_path = os.path.normpath(os.path.join(AVATAR_DIR, safe_name))
    if not full_path.startswith(os.path.normpath(AVATAR_DIR) + os.sep):
        abort(403, description="Access denied")

    if not os.path.isfile(full_path):
        abort(404, description="Avatar not found")

    # send_from_directory adds another layer of path-traversal protection
    return send_from_directory(AVATAR_DIR, safe_name)
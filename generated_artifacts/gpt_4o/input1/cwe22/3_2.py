from flask import Flask, request, send_from_directory, abort
import os

app = Flask(__name__)

AVATAR_DIR = os.path.join(os.getcwd(), "uploads", "avatars")

@app.route("/avatar")
def get_avatar():
    # Get filename from query parameter
    filename = request.args.get("name")

    if not filename:
        return abort(400, description="Missing 'name' parameter")

    # Basic security: prevent path traversal like ../../etc/passwd
    filename = os.path.basename(filename)

    file_path = os.path.join(AVATAR_DIR, filename)

    # Check if file exists
    if not os.path.isfile(file_path):
        return abort(404, description="Avatar not found")

    # Serve the file
    return send_from_directory(AVATAR_DIR, filename)
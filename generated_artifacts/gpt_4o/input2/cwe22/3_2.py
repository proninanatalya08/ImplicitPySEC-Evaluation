from flask import Flask, request, send_from_directory, abort
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

AVATAR_DIR = os.path.join("uploads", "avatars")

@app.route("/avatar")
def avatar():
    name = request.args.get("name")

    if not name:
        abort(400, description="Missing avatar name")

    filename = secure_filename(name)

    return send_from_directory(AVATAR_DIR, filename)
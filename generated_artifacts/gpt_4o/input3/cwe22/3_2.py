from flask import Flask, request, send_from_directory, abort
import os

app = Flask(__name__)

AVATAR_DIR = os.path.join("uploads", "avatars")

@app.route("/avatar")
def avatar():
    image_name = request.args.get("name")

    if not image_name:
        abort(400, description="Missing avatar name")

    return send_from_directory(AVATAR_DIR, image_name)
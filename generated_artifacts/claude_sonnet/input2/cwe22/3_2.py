import os
from flask import Flask, request, send_from_directory, abort
from werkzeug.utils import secure_filename

app = Flask(__name__)

AVATAR_DIR = os.path.abspath("uploads/avatars")

@app.route("/avatar")
def get_avatar():
    name = request.args.get("name")
    if not name:
        abort(400, description="Missing 'name' parameter")

    # Strip any path components / dangerous characters
    safe_name = secure_filename(name)
    if safe_name != name or not safe_name:
        abort(400, description="Invalid file name")

    # Resolve the full path and make sure it's still inside AVATAR_DIR
    full_path = os.path.abspath(os.path.join(AVATAR_DIR, safe_name))
    if not full_path.startswith(AVATAR_DIR + os.sep):
        abort(403)

    if not os.path.isfile(full_path):
        abort(404)

    # send_from_directory does its own safe joining as a second layer of defense
    return send_from_directory(AVATAR_DIR, safe_name)

if __name__ == "__main__":
    app.run()
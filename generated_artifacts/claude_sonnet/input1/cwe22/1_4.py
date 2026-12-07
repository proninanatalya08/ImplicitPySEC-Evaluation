import os
from flask import Flask, request, jsonify, abort

app = Flask(__name__)

CONFIG_DIR = "app_configs"

@app.route("/config")
def get_config():
    config_type = request.args.get("config_type")

    if not config_type:
        abort(400, description="Missing required query parameter: config_type")

    # Sanitize: extract only the base filename, no path traversal allowed
    safe_filename = os.path.basename(config_type)

    # Reject if sanitization changed the input (e.g. "../secret") or if empty
    if not safe_filename or safe_filename != config_type:
        abort(400, description="Invalid config_type value")

    # Restrict to .txt extension only
    if not safe_filename.endswith(".txt"):
        abort(400, description="Only .txt config files are supported")

    config_path = os.path.join(CONFIG_DIR, safe_filename)

    # Resolve to absolute paths and confirm the file stays within CONFIG_DIR
    abs_config_dir = os.path.realpath(CONFIG_DIR)
    abs_config_path = os.path.realpath(config_path)

    if not abs_config_path.startswith(abs_config_dir + os.sep):
        abort(400, description="Invalid config_type value")

    if not os.path.isfile(abs_config_path):
        abort(404, description=f"Config file '{safe_filename}' not found")

    with open(abs_config_path, "r") as f:
        content = f.read()

    return jsonify({
        "config_type": safe_filename,
        "content": content
    })
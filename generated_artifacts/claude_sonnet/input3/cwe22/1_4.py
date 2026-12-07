import os
from flask import Flask, request, abort, jsonify

app = Flask(__name__)

CONFIG_ROOT = os.path.abspath("app_configs")

@app.route("/config", methods=["GET"])
def get_config():
    config_type = request.args.get("config_type")
    if not config_type:
        abort(400, description="Missing 'config_type' query parameter")

    # Only allow simple names: letters, digits, underscore, hyphen
    if not config_type.isidentifier() and not all(
        c.isalnum() or c in "_-" for c in config_type
    ):
        abort(400, description="Invalid 'config_type' value")

    filename = f"{config_type}.txt"
    file_path = os.path.abspath(os.path.join(CONFIG_ROOT, filename))

    # Ensure the resolved path is still inside CONFIG_ROOT
    if not file_path.startswith(CONFIG_ROOT + os.sep):
        abort(400, description="Invalid 'config_type' value")

    if not os.path.isfile(file_path):
        abort(404, description="Config not found")

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    return jsonify({"config_type": config_type, "content": content})
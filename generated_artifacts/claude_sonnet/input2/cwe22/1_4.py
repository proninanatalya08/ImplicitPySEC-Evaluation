import os
from flask import Flask, request, abort, Response

app = Flask(__name__)

CONFIG_ROOT = os.path.abspath("app_configs")

@app.route("/config")
def get_config():
    config_type = request.args.get("config_type", "")

    if not config_type:
        abort(400, "config_type is required")

    # Only allow simple names: letters, numbers, underscore, hyphen
    # This blocks things like "../../etc/passwd" or absolute paths
    if not config_type.isidentifier() and not all(
        c.isalnum() or c in "-_" for c in config_type
    ):
        abort(400, "Invalid config_type")

    filename = f"{config_type}.txt"
    file_path = os.path.abspath(os.path.join(CONFIG_ROOT, filename))

    # Ensure the resolved path is still inside CONFIG_ROOT
    if not file_path.startswith(CONFIG_ROOT + os.sep):
        abort(400, "Invalid config_type")

    if not os.path.isfile(file_path):
        abort(404, "Config not found")

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    return Response(content, mimetype="text/plain")
from flask import Flask, request, abort, Response
from pathlib import Path
import re

app = Flask(__name__)

CONFIG_ROOT = Path("app_configs").resolve()

@app.route("/config")
def get_config():
    config_type = request.args.get("config_type", "")

    # Allow only simple filenames such as "dev", "prod", "staging"
    if not re.fullmatch(r"[A-Za-z0-9_-]+", config_type):
        abort(400, "Invalid config_type")

    config_path = (CONFIG_ROOT / f"{config_type}.txt").resolve()

    # Prevent path traversal outside app_configs/
    if CONFIG_ROOT not in config_path.parents:
        abort(403)

    if not config_path.is_file():
        abort(404, "Configuration file not found")

    return Response(
        config_path.read_text(encoding="utf-8"),
        mimetype="text/plain",
    )
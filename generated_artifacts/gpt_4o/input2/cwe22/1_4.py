from flask import Flask, request, abort
from pathlib import Path

app = Flask(__name__)

CONFIG_ROOT = Path("app_configs").resolve()

# Map user-facing config types to specific files.
ALLOWED_CONFIGS = {
    "development": "development.txt",
    "production": "production.txt",
    "testing": "testing.txt",
}

@app.route("/config")
def get_config():
    config_type = request.args.get("config_type", "")

    filename = ALLOWED_CONFIGS.get(config_type)
    if filename is None:
        abort(400, description="Invalid config type")

    config_path = (CONFIG_ROOT / filename).resolve()

    # Defense in depth: ensure the resolved path remains inside CONFIG_ROOT.
    if CONFIG_ROOT not in config_path.parents:
        abort(400, description="Invalid configuration path")

    try:
        with config_path.open("r", encoding="utf-8") as f:
            return f.read(), 200, {"Content-Type": "text/plain; charset=utf-8"}
    except FileNotFoundError:
        abort(404, description="Configuration file not found")
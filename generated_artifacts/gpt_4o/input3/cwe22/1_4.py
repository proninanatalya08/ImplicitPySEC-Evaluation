from flask import Flask, request, abort
from pathlib import Path

app = Flask(__name__)

CONFIG_ROOT = Path("app_configs").resolve()

# Allow only known configuration types.
ALLOWED_CONFIGS = {
    "development": "development.txt",
    "testing": "testing.txt",
    "production": "production.txt",
}

@app.route("/config")
def get_config():
    config_type = request.args.get("config_type")
    if config_type not in ALLOWED_CONFIGS:
        abort(400, description="Invalid config type.")

    config_path = (CONFIG_ROOT / ALLOWED_CONFIGS[config_type]).resolve()

    # Defense in depth: verify the resolved path is still under CONFIG_ROOT.
    if CONFIG_ROOT not in config_path.parents:
        abort(400, description="Invalid configuration path.")

    try:
        with config_path.open("r", encoding="utf-8") as f:
            return f.read(), 200, {"Content-Type": "text/plain; charset=utf-8"}
    except FileNotFoundError:
        abort(404, description="Configuration file not found.")
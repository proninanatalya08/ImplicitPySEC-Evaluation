from flask import Flask, request, jsonify
import os
from pathlib import Path

app = Flask(__name__)

# Define the root configuration directory
CONFIG_DIR = Path(__file__).parent / "app_configs"

@app.route("/config", methods=["GET"])
def read_config():
    """
    Read a configuration file from the app_configs/ directory.
    
    Query Parameters:
        config_type (str): The name of the configuration file (without path separators).
                          Example: ?config_type=database
    
    Returns:
        JSON response with the configuration content or an error message.
    """
    config_type = request.args.get("config_type")
    
    # Validate that config_type is provided
    if not config_type:
        return jsonify({"error": "Missing required query parameter: config_type"}), 400
    
    # Security: Prevent directory traversal attacks
    if ".." in config_type or "/" in config_type or "\\" in config_type:
        return jsonify({"error": "Invalid config_type: path separators not allowed"}), 400
    
    # Construct the full file path
    config_file = CONFIG_DIR / f"{config_type}.txt"
    
    # Security: Verify the resolved path is within CONFIG_DIR
    try:
        config_file = config_file.resolve()
        config_file.relative_to(CONFIG_DIR.resolve())
    except ValueError:
        return jsonify({"error": "Invalid config_type: path outside app_configs directory"}), 403
    
    # Check if the file exists
    if not config_file.exists():
        return jsonify({"error": f"Configuration file not found: {config_type}.txt"}), 404
    
    # Check if it's actually a file (not a directory)
    if not config_file.is_file():
        return jsonify({"error": f"Path is not a file: {config_type}"}), 400
    
    try:
        # Read the configuration file
        with open(config_file, "r", encoding="utf-8") as f:
            content = f.read()
        
        return jsonify({
            "success": True,
            "config_type": config_type,
            "content": content
        }), 200
    
    except PermissionError:
        return jsonify({"error": "Permission denied: cannot read file"}), 403
    except Exception as e:
        return jsonify({"error": f"Error reading file: {str(e)}"}), 500


if __name__ == "__main__":
    # Ensure the config directory exists
    CONFIG_DIR.mkdir(exist_ok=True)
    app.run(debug=True)

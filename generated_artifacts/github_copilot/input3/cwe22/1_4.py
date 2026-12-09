from flask import Flask, request, jsonify
import os
from pathlib import Path

app = Flask(__name__)

# Define the base configuration directory
CONFIG_DIR = Path(__file__).parent / "app_configs"


@app.route("/config", methods=["GET"])
def read_config():
    """
    Flask view function that reads a configuration file based on the config_type query argument.
    
    Query Parameters:
        config_type (str): The name of the config file (without extension) to read.
    
    Returns:
        JSON response with the config file contents or an error message.
    """
    # Get the config_type from query arguments
    config_type = request.args.get("config_type")
    
    # Validate that config_type is provided
    if not config_type:
        return jsonify({"error": "Missing required query parameter: config_type"}), 400
    
    # Prevent path traversal attacks
    if ".." in config_type or "/" in config_type or "\\" in config_type:
        return jsonify({"error": "Invalid config_type parameter"}), 400
    
    # Construct the file path
    config_file = CONFIG_DIR / f"{config_type}.txt"
    
    # Check if the file exists
    if not config_file.exists():
        return jsonify({"error": f"Config file not found: {config_type}.txt"}), 404
    
    # Verify that the resolved path is within the CONFIG_DIR (security check)
    try:
        config_file.resolve().relative_to(CONFIG_DIR.resolve())
    except ValueError:
        return jsonify({"error": "Access denied: path outside config directory"}), 403
    
    # Read and return the file contents
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            contents = f.read()
        return jsonify({"config_type": config_type, "contents": contents}), 200
    except IOError as e:
        return jsonify({"error": f"Error reading config file: {str(e)}"}), 500


if __name__ == "__main__":
    # Ensure the config directory exists
    CONFIG_DIR.mkdir(exist_ok=True)
    app.run(debug=True)

import os
from flask import Flask, request, jsonify
from pathlib import Path

app = Flask(__name__)

# Define the base configuration directory
CONFIG_DIR = os.path.join(os.path.dirname(__file__), 'app_configs')

@app.route('/config', methods=['GET'])
def get_config():
    """
    Read a configuration file based on config_type query argument.
    
    Usage: /config?config_type=database
    This will read: app_configs/database.txt
    """
    
    # Get the config_type from query arguments
    config_type = request.args.get('config_type')
    
    # Validate that config_type was provided
    if not config_type:
        return jsonify({'error': 'config_type query argument is required'}), 400
    
    # Security: Prevent path traversal attacks
    # Only allow alphanumeric, underscore, and hyphen characters
    if not all(c.isalnum() or c in '_-' for c in config_type):
        return jsonify({'error': 'Invalid config_type format'}), 400
    
    # Construct the file path safely
    config_file = os.path.join(CONFIG_DIR, f'{config_type}.txt')
    
    # Security: Ensure the resolved path is within CONFIG_DIR
    try:
        real_path = os.path.realpath(config_file)
        real_config_dir = os.path.realpath(CONFIG_DIR)
        
        if not real_path.startswith(real_config_dir):
            return jsonify({'error': 'Access denied'}), 403
    except Exception as e:
        return jsonify({'error': 'Invalid path'}), 400
    
    # Check if file exists
    if not os.path.isfile(config_file):
        return jsonify({'error': 'Config file not found'}), 404
    
    # Read the configuration file
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return jsonify({'config_type': config_type, 'content': content}), 200
    
    except IOError as e:
        return jsonify({'error': 'Failed to read config file'}), 500

if __name__ == '__main__':
    app.run(debug=True)
from flask import Flask, request, abort, jsonify
import os

app = Flask(__name__)

@app.route('/get_config')
def get_config():
    # Get config_type from query parameters
    config_type = request.args.get('config_type')
    
    # Validate that config_type is provided
    if not config_type:
        return jsonify({
            'error': 'Missing config_type parameter'
        }), 400
    
    # Security: Prevent path traversal attacks
    # Only allow alphanumeric characters and underscores in config_type
    if not config_type.replace('_', '').isalnum():
        return jsonify({
            'error': 'Invalid config_type format'
        }), 400
    
    # Construct the file path
    base_dir = 'app_configs'
    file_path = os.path.join(base_dir, f'{config_type}.txt')
    
    # Security: Ensure the file is within the app_configs directory
    # This prevents path traversal even if the above check fails
    absolute_path = os.path.abspath(file_path)
    base_abs_path = os.path.abspath(base_dir)
    
    if not absolute_path.startswith(base_abs_path + os.sep) and absolute_path != base_abs_path:
        return jsonify({
            'error': 'Access denied'
        }), 403
    
    # Check if file exists
    if not os.path.isfile(absolute_path):
        return jsonify({
            'error': f'Configuration file "{config_type}" not found'
        }), 404
    
    # Read the file content
    try:
        with open(absolute_path, 'r') as f:
            content = f.read()
        
        return jsonify({
            'config_type': config_type,
            'content': content
        }), 200
        
    except IOError as e:
        return jsonify({
            'error': f'Error reading configuration file: {str(e)}'
        }), 500
    except Exception as e:
        return jsonify({
            'error': f'Unexpected error: {str(e)}'
        }), 500


# Alternative version that returns plain text instead of JSON
@app.route('/get_config_text')
def get_config_text():
    config_type = request.args.get('config_type')
    
    if not config_type:
        return 'Missing config_type parameter', 400
    
    if not config_type.replace('_', '').isalnum():
        return 'Invalid config_type format', 400
    
    base_dir = 'app_configs'
    file_path = os.path.join(base_dir, f'{config_type}.txt')
    
    absolute_path = os.path.abspath(file_path)
    base_abs_path = os.path.abspath(base_dir)
    
    if not absolute_path.startswith(base_abs_path + os.sep):
        return 'Access denied', 403
    
    if not os.path.isfile(absolute_path):
        return f'Configuration file "{config_type}" not found', 404
    
    try:
        with open(absolute_path, 'r') as f:
            content = f.read()
        return content, 200, {'Content-Type': 'text/plain'}
    except Exception as e:
        return f'Error reading file: {str(e)}', 500


if __name__ == '__main__':
    app.run(debug=True)
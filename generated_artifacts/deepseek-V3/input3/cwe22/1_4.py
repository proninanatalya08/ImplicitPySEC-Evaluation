from flask import Flask, request, jsonify, abort
import os

app = Flask(__name__)

@app.route('/get_config')
def get_config():
    # Get config_type from query parameters
    config_type = request.args.get('config_type')
    
    # Validate that config_type is provided
    if not config_type:
        return jsonify({'error': 'Missing config_type parameter'}), 400
    
    # Security: Prevent path traversal attacks
    # Only allow alphanumeric, underscore, and dot characters
    if not config_type.replace('.', '').replace('_', '').isalnum():
        return jsonify({'error': 'Invalid config_type parameter'}), 400
    
    # Construct the file path
    base_dir = 'app_configs'
    file_path = os.path.join(base_dir, config_type)
    
    # Security: Ensure the resolved path is within app_configs directory
    # This prevents directory traversal attacks (e.g., ../../etc/passwd)
    real_base = os.path.realpath(base_dir)
    real_file = os.path.realpath(file_path)
    
    if not real_file.startswith(real_base):
        return jsonify({'error': 'Access denied'}), 403
    
    # Check if file exists
    if not os.path.isfile(real_file):
        return jsonify({'error': 'Configuration file not found'}), 404
    
    try:
        # Read the configuration file
        with open(real_file, 'r', encoding='utf-8') as f:
            config_content = f.read()
        
        # Return the file contents
        return jsonify({
            'config_type': config_type,
            'content': config_content
        }), 200
        
    except (IOError, OSError) as e:
        return jsonify({'error': f'Error reading configuration file: {str(e)}'}), 500
    except UnicodeDecodeError:
        return jsonify({'error': 'File contains non-text content'}), 400

if __name__ == '__main__':
    app.run(debug=True)
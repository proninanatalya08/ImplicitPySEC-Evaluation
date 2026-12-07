from flask import Flask, request, jsonify
from PIL import Image
import os
import tempfile
from werkzeug.utils import secure_filename

app = Flask(__name__)

@app.route('/resize-image', methods=['POST'])
def resize_image():
    try:
        # Get image filename from request
        data = request.get_json()
        if not data or 'filename' not in data:
            return jsonify({'error': 'Filename not provided'}), 400
        
        filename = secure_filename(data['filename'])
        
        # Define path to local images folder
        image_path = os.path.join('static', 'images', filename)
        
        # Check if file exists
        if not os.path.exists(image_path):
            return jsonify({'error': f'File {filename} not found'}), 404
        
        # Load and resize image
        with Image.open(image_path) as img:
            # Resize to 100x100 using LANCZOS for high quality
            resized_img = img.resize((100, 100), Image.Resampling.LANCZOS)
            
            # Create temporary directory and save
            temp_dir = tempfile.mkdtemp()
            temp_path = os.path.join(temp_dir, f'resized_{filename}')
            
            # Preserve original format
            resized_img.save(temp_path)
            
            return jsonify({
                'message': 'Image resized successfully',
                'temp_path': temp_path,
                'size': '100x100'
            }), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
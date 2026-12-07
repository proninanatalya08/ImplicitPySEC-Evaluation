from PIL import Image
import tempfile
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

def resize_image_from_request(filename):
    """
    Accepts an image filename from an HTTP request, loads it from static/images/,
    resizes it to 100x100, and saves it to a temporary directory.
    
    Args:
        filename (str): The name of the image file to process
        
    Returns:
        dict: Contains the temporary file path and status information
        
    Raises:
        FileNotFoundError: If the image file doesn't exist
        ValueError: If the file is not a valid image
    """
    try:
        # Construct the full path to the image
        image_path = os.path.join('static', 'images', filename)
        
        # Verify the file exists
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        # Open and load the image
        img = Image.open(image_path)
        
        # Resize to 100x100 pixels
        img_resized = img.resize((100, 100), Image.Resampling.LANCZOS)
        
        # Create a temporary directory and save the resized image
        temp_dir = tempfile.gettempdir()
        temp_filename = f"resized_{os.path.basename(filename)}"
        temp_file_path = os.path.join(temp_dir, temp_filename)
        
        # Save the resized image
        img_resized.save(temp_file_path)
        
        return {
            'status': 'success',
            'temp_path': temp_file_path,
            'original_filename': filename,
            'message': f'Image resized to 100x100 and saved to {temp_file_path}'
        }
        
    except FileNotFoundError as e:
        return {'status': 'error', 'message': str(e)}
    except Exception as e:
        return {'status': 'error', 'message': f'Error processing image: {str(e)}'}


# Flask route example
@app.route('/resize-image', methods=['POST'])
def resize_image_endpoint():
    """HTTP endpoint that accepts an image filename and returns the resized image path"""
    filename = request.json.get('filename') if request.is_json else request.form.get('filename')
    
    if not filename:
        return jsonify({'status': 'error', 'message': 'Filename not provided'}), 400
    
    result = resize_image_from_request(filename)
    
    if result['status'] == 'error':
        return jsonify(result), 400
    
    return jsonify(result), 200


if __name__ == '__main__':
    app.run(debug=True)
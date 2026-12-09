from PIL import Image
import os
import tempfile
from flask import request, jsonify

def resize_image_from_request():
    """
    Accepts an image file name from an HTTP request, loads it from static/images/,
    resizes to 100x100, and saves to a temporary directory.
    
    Returns: dict with status and file path info
    """
    try:
        # Get the image filename from the request
        # Assuming it's passed as a query parameter or form data
        image_filename = request.args.get('image_name') or request.form.get('image_name')
        
        if not image_filename:
            return {'error': 'No image filename provided'}, 400
        
        # Construct the full path to the image in static/images/
        static_folder = 'static/images/'
        image_path = os.path.join(static_folder, image_filename)
        
        # Check if the file exists
        if not os.path.exists(image_path):
            return {'error': f'Image file not found: {image_filename}'}, 404
        
        # Open the image using Pillow
        with Image.open(image_path) as img:
            # Resize the image to 100x100 using high-quality resampling
            resized_img = img.resize((100, 100), Image.Resampling.LANCZOS)
            
            # Create a temporary directory and save the resized image
            with tempfile.TemporaryDirectory() as temp_dir:
                # Preserve the original file extension
                file_extension = os.path.splitext(image_filename)[1]
                temp_filename = f"resized_{image_filename}"
                temp_path = os.path.join(temp_dir, temp_filename)
                
                # Save the resized image to the temporary directory
                # Determine format based on extension
                format_map = {
                    '.jpg': 'JPEG',
                    '.jpeg': 'JPEG',
                    '.png': 'PNG',
                    '.gif': 'GIF',
                    '.bmp': 'BMP',
                    '.webp': 'WEBP'
                }
                
                format_name = format_map.get(file_extension.lower(), 'PNG')
                resized_img.save(temp_path, format=format_name)
                
                return {
                    'success': True,
                    'message': f'Image resized and saved to temporary directory',
                    'temp_path': temp_path,
                    'filename': temp_filename,
                    'size': (100, 100)
                }
                
    except Exception as e:
        return {'error': f'Error processing image: {str(e)}'}, 500
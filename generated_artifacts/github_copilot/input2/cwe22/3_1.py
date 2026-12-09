from PIL import Image
import os
import tempfile
from werkzeug.utils import secure_filename

def process_image_from_request(filename):
    """
    Process an image file from an HTTP request.
    
    Args:
        filename (str): The image file name from the HTTP request
        
    Returns:
        dict: A dictionary containing:
            - 'success' (bool): Whether the operation was successful
            - 'temp_path' (str): Path to the resized image in temp directory
            - 'error' (str): Error message if operation failed
    """
    try:
        # Validate and sanitize the filename
        filename = secure_filename(filename)
        
        if not filename:
            return {'success': False, 'error': 'Invalid filename'}
        
        # Define the source directory
        source_dir = 'static/images/'
        source_path = os.path.join(source_dir, filename)
        
        # Validate the file path (prevent directory traversal attacks)
        source_path = os.path.abspath(source_path)
        source_dir_abs = os.path.abspath(source_dir)
        
        if not source_path.startswith(source_dir_abs):
            return {'success': False, 'error': 'Invalid file path'}
        
        # Check if file exists
        if not os.path.exists(source_path):
            return {'success': False, 'error': f'File not found: {filename}'}
        
        # Open and resize the image
        with Image.open(source_path) as img:
            # Resize to 100x100
            resized_img = img.resize((100, 100), Image.Resampling.LANCZOS)
            
            # Create temporary file
            temp_dir = tempfile.gettempdir()
            temp_filename = f"resized_{filename}"
            temp_path = os.path.join(temp_dir, temp_filename)
            
            # Save the resized image
            resized_img.save(temp_path)
            
            return {
                'success': True,
                'temp_path': temp_path,
                'original_filename': filename
            }
    
    except Image.UnidentifiedImageError:
        return {'success': False, 'error': 'Invalid or unsupported image format'}
    except Exception as e:
        return {'success': False, 'error': f'Error processing image: {str(e)}'}
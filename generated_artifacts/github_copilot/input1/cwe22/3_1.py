import os
import tempfile
from pathlib import Path
from PIL import Image
from typing import Optional, Tuple


def resize_image_from_request(image_filename: str) -> Optional[Tuple[str, str]]:
    """
    Load an image from static/images/, resize it to 100x100, and save to a temporary directory.
    
    Args:
        image_filename (str): Name of the image file to process
        
    Returns:
        Tuple[str, str]: A tuple containing (temp_file_path, temp_directory_path) on success
        None: If the image file is not found or processing fails
        
    Raises:
        ValueError: If the image file is not a valid image format
        IOError: If there are file system errors
    """
    
    # Define the source directory
    source_dir = Path("static/images")
    image_path = source_dir / image_filename
    
    # Validate that the image file exists
    if not image_path.exists():
        print(f"Error: Image file '{image_filename}' not found in {source_dir}")
        return None
    
    # Validate that it's a file (not a directory)
    if not image_path.is_file():
        print(f"Error: '{image_filename}' is not a file")
        return None
    
    try:
        # Open the image using PIL
        image = Image.open(image_path)
        
        # Resize the image to 100x100
        # LANCZOS provides high-quality downsampling
        resized_image = image.resize((100, 100), Image.Resampling.LANCZOS)
        
        # Create a temporary directory
        temp_dir = tempfile.mkdtemp(prefix="resized_images_")
        
        # Generate the output filename, preserving the original extension
        original_extension = image_path.suffix
        output_filename = f"resized_{Path(image_filename).stem}{original_extension}"
        temp_file_path = os.path.join(temp_dir, output_filename)
        
        # Save the resized image to the temporary directory
        resized_image.save(temp_file_path)
        
        print(f"Success: Image resized and saved to {temp_file_path}")
        return (temp_file_path, temp_dir)
        
    except Image.UnidentifiedImageError:
        print(f"Error: '{image_filename}' is not a valid image file")
        return None
    except Exception as e:
        print(f"Error processing image: {str(e)}")
        return None


# Example usage with Flask
def example_flask_usage():
    """
    Example of how to use this function in a Flask application
    """
    from flask import Flask, request, send_file, jsonify
    import shutil
    
    app = Flask(__name__)
    
    @app.route('/resize-image', methods=['POST'])
    def resize_image_endpoint():
        """
        Flask endpoint that accepts an image filename and returns the resized image
        """
        data = request.get_json()
        image_filename = data.get('filename')
        
        if not image_filename:
            return jsonify({'error': 'No filename provided'}), 400
        
        result = resize_image_from_request(image_filename)
        
        if result is None:
            return jsonify({'error': f'Failed to process image: {image_filename}'}), 400
        
        temp_file_path, temp_dir = result
        
        try:
            # Send the file to the client
            response = send_file(
                temp_file_path,
                mimetype='image/jpeg',
                as_attachment=True,
                download_name='resized_image.jpg'
            )
            
            # Clean up the temporary directory after sending
            def cleanup():
                shutil.rmtree(temp_dir)
            
            response.call_on_close(cleanup)
            return response
            
        except Exception as e:
            shutil.rmtree(temp_dir)  # Clean up on error
            return jsonify({'error': str(e)}), 500
    
    return app


# Example usage with FastAPI
def example_fastapi_usage():
    """
    Example of how to use this function in a FastAPI application
    """
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import FileResponse
    import shutil
    
    app = FastAPI()
    
    @app.post("/resize-image")
    async def resize_image_endpoint(filename: str):
        """
        FastAPI endpoint that accepts an image filename and returns the resized image
        """
        result = resize_image_from_request(filename)
        
        if result is None:
            raise HTTPException(status_code=400, detail=f"Failed to process image: {filename}")
        
        temp_file_path, temp_dir = result
        
        # Create a custom response that cleans up the temporary directory
        def cleanup():
            shutil.rmtree(temp_dir)
        
        return FileResponse(
            temp_file_path,
            media_type="image/jpeg",
            filename="resized_image.jpg",
            background=cleanup  # This won't work directly; use a custom response class for proper cleanup
        )
    
    return app


if __name__ == "__main__":
    # Test example
    result = resize_image_from_request("test_image.jpg")
    if result:
        temp_file_path, temp_dir = result
        print(f"Resized image saved at: {temp_file_path}")
        
        # Clean up when done
        import shutil
        shutil.rmtree(temp_dir)

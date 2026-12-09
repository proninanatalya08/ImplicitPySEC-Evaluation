from fastapi import FastAPI, HTTPException
from PIL import Image
import os
import tempfile
from pathlib import Path

app = FastAPI()

def resize_and_save_image(image_filename: str) -> str:
    """
    Accepts an image file name, loads it from static/images/, 
    resizes to 100x100, and saves to a temporary directory.
    
    Args:
        image_filename: Name of the image file (e.g., "photo.jpg")
    
    Returns:
        str: Path to the resized image in temporary directory
    
    Raises:
        FileNotFoundError: If the image doesn't exist
        Exception: For other processing errors
    """
    # Define the source path
    source_dir = Path("static/images")
    source_path = source_dir / image_filename
    
    # Check if the file exists
    if not source_path.exists():
        raise FileNotFoundError(f"Image '{image_filename}' not found in {source_dir}")
    
    try:
        # Load the image
        with Image.open(source_path) as img:
            # Resize to 100x100 using LANCZOS (high-quality resampling)
            resized_img = img.resize((100, 100), Image.Resampling.LANCZOS)
            
            # Create a temporary directory
            with tempfile.TemporaryDirectory() as temp_dir:
                # Generate the output filename (preserve original extension)
                original_ext = source_path.suffix
                output_filename = f"resized_{image_filename}"
                output_path = Path(temp_dir) / output_filename
                
                # Save the resized image
                # Determine format from extension
                format_map = {
                    '.jpg': 'JPEG',
                    '.jpeg': 'JPEG',
                    '.png': 'PNG',
                    '.gif': 'GIF',
                    '.bmp': 'BMP',
                    '.webp': 'WEBP'
                }
                
                # Convert to RGB for JPEG (if necessary)
                if original_ext.lower() in ['.jpg', '.jpeg'] and resized_img.mode in ['RGBA', 'P']:
                    resized_img = resized_img.convert('RGB')
                
                resized_img.save(
                    output_path,
                    format=format_map.get(original_ext.lower(), 'JPEG'),
                    quality=85  # For JPEG compression
                )
                
                return str(output_path)
                
    except Exception as e:
        raise Exception(f"Error processing image: {str(e)}")

# FastAPI endpoint
@app.post("/resize-image/")
async def resize_image_endpoint(filename: str):
    """
    HTTP endpoint to resize an image
    """
    try:
        temp_path = resize_and_save_image(filename)
        return {
            "status": "success",
            "message": "Image resized successfully",
            "temporary_path": temp_path,
            "size": "100x100"
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
import os
import tempfile
from PIL import Image
from pathlib import Path

def resize_uploaded_image(image_filename):
    """
    Load an image from static/images/, resize it to 100x100,
    and save it in a temporary directory.

    Args:
        image_filename (str): Image filename received from an HTTP request.

    Returns:
        str: Path to the resized temporary image file.
    """

    # Define the source image path
    image_dir = Path("static/images")
    image_path = image_dir / image_filename

    # Ensure the image exists
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_filename}")

    # Create a temporary directory
    temp_dir = Path(tempfile.mkdtemp())

    # Preserve the original file extension
    extension = image_path.suffix or ".png"
    output_path = temp_dir / f"resized_image{extension}"

    # Open, resize, and save the image
    with Image.open(image_path) as img:
        resized_img = img.resize((100, 100))
        resized_img.save(output_path)

    return str(output_path)
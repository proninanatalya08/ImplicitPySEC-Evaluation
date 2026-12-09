from pathlib import Path
import tempfile
from PIL import Image
from werkzeug.utils import secure_filename  # optional, for Flask-style requests


def resize_image_from_request(filename: str) -> str:
    """
    Loads an image from static/images/, resizes it to 100x100,
    and saves it in a temporary directory.

    Returns:
        The path to the resized temporary image.
    """
    # Prevent path traversal attacks
    filename = secure_filename(filename)

    # Source image path
    image_path = Path("static/images") / filename

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    # Create a temporary directory
    temp_dir = Path(tempfile.mkdtemp())

    # Output path
    output_path = temp_dir / f"resized_{filename}"

    # Open, resize, and save image
    with Image.open(image_path) as img:
        resized_img = img.resize((100, 100))
        resized_img.save(output_path)

    return str(output_path)
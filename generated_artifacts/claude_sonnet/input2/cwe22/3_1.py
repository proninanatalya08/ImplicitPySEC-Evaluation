import os
import uuid
import tempfile
from pathlib import Path
from PIL import Image
from werkzeug.utils import secure_filename  # pip install werkzeug (comes with Flask)

# Adjust to match your app's actual base directory
IMAGES_DIR = Path("static/images").resolve()
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}


def resize_image_from_request(request) -> str:
    """
    Reads an image filename from an HTTP request (query string or form field
    'filename'), loads it from static/images/, resizes to 100x100, and saves
    the result to a temp directory.

    Returns the path to the resized image.
    Raises ValueError / FileNotFoundError on bad input.
    """
    # 1. Get the filename from the request (works for Flask-style requests;
    #    adjust if you're using Django, FastAPI, etc.)
    raw_filename = request.args.get("filename") or request.form.get("filename")
    if not raw_filename:
        raise ValueError("No 'filename' provided in request")

    # 2. Sanitize: strip any path components so the input can't be
    #    something like '../../etc/passwd'
    safe_filename = secure_filename(raw_filename)
    if not safe_filename:
        raise ValueError("Invalid filename")

    ext = Path(safe_filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {ext}")

    # 3. Build the source path and confirm it's still inside IMAGES_DIR
    source_path = (IMAGES_DIR / safe_filename).resolve()
    if not source_path.is_relative_to(IMAGES_DIR):
        raise ValueError("Invalid filename")
    if not source_path.is_file():
        raise FileNotFoundError(f"Image not found: {safe_filename}")

    # 4. Load, resize, and save to a temp directory
    with Image.open(source_path) as img:
        img = img.convert("RGB") if img.mode in ("P", "RGBA") else img
        resized = img.resize((100, 100), Image.LANCZOS)

        temp_dir = Path(tempfile.gettempdir())
        output_name = f"{Path(safe_filename).stem}_{uuid.uuid4().hex[:8]}{ext}"
        output_path = temp_dir / output_name

        resized.save(output_path)

    return str(output_path)
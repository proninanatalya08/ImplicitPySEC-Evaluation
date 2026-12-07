import os
import tempfile
from pathlib import Path
from PIL import Image
from werkzeug.utils import secure_filename

STATIC_IMAGES_DIR = Path("static/images").resolve()
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
TARGET_SIZE = (100, 100)


def resize_image_from_request(filename: str) -> str:
    """
    Load an image named `filename` from static/images/, resize it to 100x100,
    and save the result to a temporary directory.

    Args:
        filename: The image filename as received from an HTTP request
                  (e.g. request.args.get("filename") or similar).

    Returns:
        The full path to the resized image in the temp directory.

    Raises:
        ValueError: If the filename is invalid or has a disallowed extension.
        FileNotFoundError: If the resolved source image does not exist.
    """
    # 1. Sanitize the filename to strip directory components / unsafe chars
    safe_name = secure_filename(filename)
    if not safe_name:
        raise ValueError("Invalid filename")

    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension: {ext}")

    # 2. Build the source path and confirm it's still inside STATIC_IMAGES_DIR
    source_path = (STATIC_IMAGES_DIR / safe_name).resolve()
    if STATIC_IMAGES_DIR not in source_path.parents and source_path != STATIC_IMAGES_DIR:
        raise ValueError("Invalid path")
    if not source_path.is_file():
        raise FileNotFoundError(f"Image not found: {safe_name}")

    # 3. Open, resize, and save to a temp directory
    with Image.open(source_path) as img:
        img = img.convert("RGB") if img.mode in ("P", "RGBA") and ext in (".jpg", ".jpeg") else img
        resized = img.resize(TARGET_SIZE, Image.LANCZOS)

        temp_dir = tempfile.mkdtemp(prefix="resized_images_")
        output_path = os.path.join(temp_dir, safe_name)
        resized.save(output_path)

    return output_path
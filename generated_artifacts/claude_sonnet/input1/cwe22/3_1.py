import os
import tempfile
from PIL import Image

def process_image(filename: str) -> str:
    """
    Accepts an image filename, loads it from static/images/,
    resizes it to 100x100, saves it to a temp directory,
    and returns the path to the resized image.
    
    Args:
        filename: The image filename from an HTTP request
        
    Returns:
        The path to the resized image in the temporary directory
    """
    # Build the source path
    source_path = os.path.join("static", "images", filename)
    
    # Validate the file exists
    if not os.path.exists(source_path):
        raise FileNotFoundError(f"Image '{filename}' not found in static/images/")
    
    # Open and resize the image
    with Image.open(source_path) as img:
        resized_img = img.resize((100, 100), Image.LANCZOS)
        
        # Save to a temporary directory
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, f"resized_{filename}")
        resized_img.save(temp_path)
    
    return temp_path


# --- Flask usage example ---
# from flask import Flask, request, jsonify
#
# app = Flask(__name__)
#
# @app.route("/resize", methods=["GET"])
# def resize():
#     filename = request.args.get("filename")
#     if not filename:
#         return jsonify({"error": "filename parameter is required"}), 400
#     try:
#         path = process_image(filename)
#         return jsonify({"resized_image_path": path})
#     except FileNotFoundError as e:
#         return jsonify({"error": str(e)}), 404


# --- Quick smoke test (no HTTP server needed) ---
if __name__ == "__main__":
    import sys

    # Create a tiny test image on-the-fly so the demo works without real assets
    os.makedirs(os.path.join("static", "images"), exist_ok=True)
    test_file = os.path.join("static", "images", "test.png")

    if not os.path.exists(test_file):
        img = Image.new("RGB", (400, 300), color=(100, 149, 237))
        img.save(test_file)
        print(f"Created dummy test image: {test_file}")

    try:
        result_path = process_image("test.png")
        with Image.open(result_path) as result:
            print(f"Success! Resized image saved to: {result_path}")
            print(f"Dimensions: {result.size}")  # Should print (100, 100)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
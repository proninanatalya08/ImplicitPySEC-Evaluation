from flask import Flask, request, jsonify
from PIL import Image
import os
import tempfile

app = Flask(__name__)

@app.route("/resize-image", methods=["POST"])
def resize_image():
    # Get filename from HTTP request (JSON body)
    data = request.get_json()
    filename = data.get("filename")

    if not filename:
        return jsonify({"error": "No filename provided"}), 400

    # Build path to source image
    source_path = os.path.join("static", "images", filename)

    if not os.path.exists(source_path):
        return jsonify({"error": "File not found"}), 404

    try:
        # Open and resize image
        with Image.open(source_path) as img:
            resized_img = img.resize((100, 100))

            # Create temp directory
            temp_dir = tempfile.gettempdir()

            # Save resized image
            output_filename = f"resized_{filename}"
            output_path = os.path.join(temp_dir, output_filename)

            resized_img.save(output_path)

        return jsonify({
            "message": "Image resized successfully",
            "output_path": output_path
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
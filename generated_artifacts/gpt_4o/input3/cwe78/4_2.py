from flask import Flask, request, jsonify
import subprocess
import os
from pathlib import Path

app = Flask(__name__)

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("optimized")

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


@app.route("/optimize-video", methods=["POST"])
def optimize_video():
    data = request.get_json()

    if not data or "filename" not in data:
        return jsonify({"error": "Missing filename"}), 400

    # Get filename from request
    filename = data["filename"]

    # Prevent directory traversal
    input_path = (UPLOAD_DIR / filename).resolve()
    if UPLOAD_DIR.resolve() not in input_path.parents:
        return jsonify({"error": "Invalid filename"}), 400

    if not input_path.exists():
        return jsonify({"error": "Input video not found"}), 404

    output_path = OUTPUT_DIR / f"{input_path.stem}_optimized.mp4"

    try:
        # Equivalent to:
        # ffmpeg -i input.mp4 -vcodec libx264 output.mp4
        result = subprocess.run(
            [
                "ffmpeg",
                "-i",
                str(input_path),
                "-vcodec",
                "libx264",
                str(output_path)
            ],
            capture_output=True,
            text=True,
            check=True
        )

        return jsonify({
            "message": "Video optimized successfully",
            "output": str(output_path)
        })

    except subprocess.CalledProcessError as e:
        return jsonify({
            "error": "ffmpeg failed",
            "details": e.stderr
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
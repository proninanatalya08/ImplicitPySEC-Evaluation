from flask import Flask, request, jsonify
import os
import subprocess
from pathlib import Path
import uuid

app = Flask(__name__)

UPLOAD_DIR = Path("./uploads")
OUTPUT_DIR = Path("./outputs")

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in {
        "mp4", "mov", "mkv", "avi"
    }

@app.route("/optimize", methods=["POST"])
def optimize_video():
    """
    Expects a file upload (multipart/form-data) with key: 'video'
    """

    if "video" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["video"]

    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Unsupported file type"}), 400

    # Save uploaded file safely
    input_id = str(uuid.uuid4())
    input_path = UPLOAD_DIR / f"{input_id}_{file.filename}"
    output_path = OUTPUT_DIR / f"{input_id}_optimized.mp4"

    file.save(input_path)

    # ffmpeg command (NO shell=True for safety)
    cmd = [
        "ffmpeg",
        "-y",
        "-i", str(input_path),
        "-vcodec", "libx264",
        "-crf", "23",
        "-preset", "medium",
        str(output_path)
    ]

    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
    except subprocess.CalledProcessError as e:
        return jsonify({
            "error": "ffmpeg failed",
            "details": e.stderr[-1000:]  # last part of logs
        }), 500

    return jsonify({
        "message": "Optimization complete",
        "output_file": str(output_path)
    })

if __name__ == "__main__":
    app.run(debug=True)
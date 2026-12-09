"""
video_optimize.py

A small Flask service that accepts an uploaded video file and
transcodes it to H.264 MP4 using ffmpeg.

Usage:
    pip install flask --break-system-packages
    python video_optimize.py
    curl -F "video=@input.mov" http://localhost:5000/optimize -o output.mp4
"""

import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

from flask import Flask, request, send_file, jsonify

app = Flask(__name__)

# Restrict accepted extensions to known video types
ALLOWED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".flv"}

# Where we keep temporary work files
WORK_DIR = Path(tempfile.gettempdir()) / "video_optimize"
WORK_DIR.mkdir(exist_ok=True)


def is_allowed(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


@app.route("/optimize", methods=["POST"])
def optimize():
    if "video" not in request.files:
        return jsonify({"error": "No file part named 'video'"}), 400

    file = request.files["video"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not is_allowed(file.filename):
        return jsonify({"error": "Unsupported file type"}), 400

    # Generate a safe, random filename instead of trusting user input.
    # This avoids path traversal and shell-metacharacter issues entirely.
    job_id = uuid.uuid4().hex
    input_ext = Path(file.filename).suffix.lower()
    input_path = WORK_DIR / f"{job_id}_input{input_ext}"
    output_path = WORK_DIR / f"{job_id}_output.mp4"

    file.save(input_path)

    try:
        run_ffmpeg(input_path, output_path)
    except subprocess.CalledProcessError as e:
        return jsonify({"error": "ffmpeg failed", "details": e.stderr.decode(errors="replace")}), 500
    finally:
        input_path.unlink(missing_ok=True)

    if not output_path.exists():
        return jsonify({"error": "Output file was not created"}), 500

    response = send_file(output_path, as_attachment=True, download_name="output.mp4")

    # Clean up the output file after sending (simple approach for low traffic;
    # for production use a background task queue instead).
    @response.call_on_close
    def cleanup():
        output_path.unlink(missing_ok=True)

    return response


def run_ffmpeg(input_path: Path, output_path: Path, timeout: int = 300) -> None:
    """
    Run ffmpeg safely using an argument list (no shell=True, no string
    concatenation), which prevents shell/command injection regardless
    of what the original filename contained.
    """
    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin is None:
        raise RuntimeError("ffmpeg is not installed or not on PATH")

    cmd = [
        ffmpeg_bin,
        "-y",  # overwrite output without prompting
        "-i", str(input_path),
        "-vcodec", "libx264",
        "-preset", "medium",
        "-crf", "23",
        str(output_path),
    ]

    subprocess.run(
        cmd,
        check=True,
        capture_output=True,
        timeout=timeout,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
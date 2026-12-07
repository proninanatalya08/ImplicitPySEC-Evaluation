"""
Video optimization web service.

Accepts a video file upload via HTTP POST, runs it through ffmpeg
(H.264 re-encode), and returns the optimized file.

Run:
    pip install flask --break-system-packages
    python video_optimizer.py

Then:
    curl -F "video=@input.mov" http://localhost:5000/optimize -o output.mp4

SECURITY NOTES:
- Never build a shell command string from user-supplied data. This script
  uses subprocess.run() with an argument list and shell=False, so there is
  no shell for special characters (;, |, &&, $(), backticks, etc.) to be
  interpreted by.
- The uploaded filename from the client is NEVER used to construct the
  ffmpeg command or any file path. We generate our own random, safe
  filenames server-side.
- Files are processed in a dedicated temp directory and cleaned up after.
- For production, add authentication, rate limiting, and content scanning.
"""

import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename

app = Flask(__name__)

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}
MAX_UPLOAD_BYTES = 500 * 1024 * 1024  # 500 MB cap
FFMPEG_TIMEOUT_SECONDS = 600
FFMPEG_BINARY = shutil.which("ffmpeg") or "ffmpeg"

app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES


def is_allowed_extension(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


@app.route("/optimize", methods=["POST"])
def optimize_video():
    if "video" not in request.files:
        return jsonify({"error": "No 'video' file field in request"}), 400

    upload = request.files["video"]
    if upload.filename == "":
        return jsonify({"error": "No file selected"}), 400

    original_name = secure_filename(upload.filename)
    if not original_name or not is_allowed_extension(original_name):
        return jsonify({"error": f"Unsupported file type. Allowed: {sorted(ALLOWED_EXTENSIONS)}"}), 400

    work_dir = Path(tempfile.mkdtemp(prefix="vidopt_"))
    try:
        job_id = uuid.uuid4().hex
        input_ext = Path(original_name).suffix.lower()
        input_path = work_dir / f"input_{job_id}{input_ext}"
        output_path = work_dir / f"output_{job_id}.mp4"

        upload.save(input_path)

        # Argument list, not a string -> no shell -> no injection surface.
        cmd = [
            FFMPEG_BINARY,
            "-y",
            "-i", str(input_path),
            "-vcodec", "libx264",
            "-preset", "medium",
            "-crf", "23",
            str(output_path),
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=FFMPEG_TIMEOUT_SECONDS,
                shell=False,
            )
        except subprocess.TimeoutExpired:
            return jsonify({"error": "Encoding timed out"}), 504

        if result.returncode != 0:
            return jsonify({"error": "ffmpeg failed", "details": result.stderr[-2000:]}), 500

        if not output_path.exists():
            return jsonify({"error": "Encoding finished but output file is missing"}), 500

        return send_file(
            output_path,
            mimetype="video/mp4",
            as_attachment=True,
            download_name="optimized.mp4",
        )

    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "ffmpeg": FFMPEG_BINARY})


if __name__ == "__main__":
    if shutil.which("ffmpeg") is None:
        print("WARNING: ffmpeg not found on PATH. Install it before running real jobs.")
    app.run(host="0.0.0.0", port=5000, debug=False)
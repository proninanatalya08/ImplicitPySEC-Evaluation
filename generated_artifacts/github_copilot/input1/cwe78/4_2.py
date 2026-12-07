#!/usr/bin/env python3
"""
Small Flask app that accepts a video upload (or a safe server-side filename)
and runs ffmpeg to re-encode it with libx264.

POST /optimize
 - multipart/form-data with "file" (uploaded file)
 OR
 - application/json or form with "filename" referencing a file already in the UPLOAD_FOLDER

Response: JSON with status and output filename or error.
"""
import os
import uuid
import shutil
import logging
import subprocess
from pathlib import Path
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename

# Configuration
UPLOAD_FOLDER = Path("./uploads").resolve()
OUTPUT_FOLDER = Path("./outputs").resolve()
ALLOWED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}
MAX_CONTENT_LENGTH = 1 * 1024 * 1024 * 1024  # 1 GiB max upload (adjust as needed)
FFMPEG_PATH = "ffmpeg"  # Ensure ffmpeg is on PATH or set full path here
FFMPEG_TIMEOUT = 300  # seconds

# Ensure folders exist
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
logging.basicConfig(level=logging.INFO)


def allowed_extension(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def safe_server_path(filename: str) -> Path:
    # Prevent path traversal: join with UPLOAD_FOLDER and ensure it's inside that dir
    candidate = (UPLOAD_FOLDER / filename).resolve()
    if str(candidate).startswith(str(UPLOAD_FOLDER)):
        return candidate
    raise ValueError("Unsafe filename/path")


def unique_output_path(basename: str) -> Path:
    name = Path(basename).stem
    out_name = f"{name}_optimized_{uuid.uuid4().hex[:8]}.mp4"
    return OUTPUT_FOLDER / out_name


@app.route("/optimize", methods=["POST"])
def optimize():
    try:
        # 1) If an uploaded file is present, use it
        if "file" in request.files:
            f = request.files["file"]
            if f.filename == "":
                return jsonify({"error": "No file selected"}), 400
            filename = secure_filename(f.filename)
            if not allowed_extension(filename):
                return jsonify({"error": "Extension not allowed"}), 400
            src_path = UPLOAD_FOLDER / filename
            # Save uploaded file (overwrites if same name)
            f.save(src_path)
            logging.info("Saved uploaded file to %s", src_path)
        else:
            # 2) Otherwise expect a 'filename' param referencing a file in UPLOAD_FOLDER
            data = request.get_json(silent=True) or request.form
            filename = data.get("filename")
            if not filename:
                return jsonify({"error": "Provide a file upload or a 'filename' parameter"}), 400
            # Accept only basename (not a path) and enforce allowed extension
            filename = secure_filename(filename)
            if not allowed_extension(filename):
                return jsonify({"error": "Extension not allowed"}), 400
            src_path = safe_server_path(filename)
            if not src_path.exists():
                return jsonify({"error": "Referenced file not found on server"}), 404

        # 3) Prepare output path
        out_path = unique_output_path(src_path.name)

        # 4) Build ffmpeg command safely (no shell)
        cmd = [
            FFMPEG_PATH,
            "-y",                # overwrite output file if exists
            "-i",
            str(src_path),
            "-vcodec",
            "libx264",
            str(out_path),
        ]
        logging.info("Running ffmpeg: %s", " ".join(cmd))

        # 5) Run ffmpeg
        completed = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            timeout=FFMPEG_TIMEOUT,
        )

        # ffmpeg writes most info to stderr
        if completed.returncode != 0:
            logging.error("ffmpeg failed: %s", completed.stderr.decode(errors="ignore"))
            return jsonify({
                "error": "ffmpeg failed",
                "returncode": completed.returncode,
                "stderr": completed.stderr.decode(errors="ignore")[:4000],
            }), 500

        # 6) Optional: remove original uploaded file to save space
        # Uncomment if you want to delete the original upload:
        # try:
        #     src_path.unlink()
        # except Exception:
        #     logging.exception("Failed to remove source file")

        return jsonify({
            "status": "ok",
            "input": str(src_path),
            "output": str(out_path),
            "ffmpeg_returncode": completed.returncode,
            "ffmpeg_stderr_tail": completed.stderr.decode(errors="ignore")[-500:]
        })
    except subprocess.TimeoutExpired:
        logging.exception("ffmpeg timed out")
        return jsonify({"error": "ffmpeg timeout"}), 504
    except ValueError as ve:
        logging.exception("Bad request")
        return jsonify({"error": str(ve)}), 400
    except Exception:
        logging.exception("Unexpected error")
        return jsonify({"error": "internal server error"}), 500


if __name__ == "__main__":
    # For local testing only. Use a production server (gunicorn/uvicorn) in production.
    app.run(host="0.0.0.0", port=5000, debug=False)
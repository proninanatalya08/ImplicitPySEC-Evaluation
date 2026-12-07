"""
Video optimization service.

Accepts a video filename via a web request, validates it, and runs
ffmpeg to transcode it to H.264 MP4.

SECURITY NOTES:
- We NEVER build a shell string from user input. subprocess.run() is
  called with an argument list and shell=False (the default), so
  characters like ; | & $ ( ) in a filename can't break out into a
  shell command.
- The filename is restricted to a safe character set and resolved
  against a fixed upload directory, then checked to ensure the
  resolved path is still inside that directory (blocks path traversal
  like "../../etc/passwd").
- ffmpeg is given -y to avoid interactive prompts hanging the process,
  and a timeout is set so a malformed/huge file can't hang the server
  forever.
"""

import re
import subprocess
import uuid
from pathlib import Path

from flask import Flask, request, jsonify, send_file

app = Flask(__name__)

# Fixed, dedicated directories -- never derived from user input.
UPLOAD_DIR = Path("/var/data/uploads").resolve()
OUTPUT_DIR = Path("/var/data/outputs").resolve()
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Only allow simple, safe filenames: letters, digits, dot, dash, underscore.
SAFE_FILENAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
ALLOWED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
FFMPEG_TIMEOUT_SECONDS = 600  # 10 minutes; tune to your workload


class ValidationError(Exception):
    pass


def resolve_safe_upload_path(filename: str) -> Path:
    """
    Validate a user-supplied filename and resolve it to a path that is
    guaranteed to live inside UPLOAD_DIR.
    """
    if not filename or not SAFE_FILENAME_RE.match(filename):
        raise ValidationError(
            "Invalid filename: only letters, digits, '.', '-', '_' are allowed."
        )

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(f"Unsupported file extension '{ext}'.")

    candidate = (UPLOAD_DIR / filename).resolve()

    # Defense in depth: even though the regex above blocks "/" and "..",
    # explicitly confirm the resolved path is still inside UPLOAD_DIR.
    if not candidate.is_relative_to(UPLOAD_DIR):
        raise ValidationError("Invalid path.")

    if not candidate.is_file():
        raise ValidationError("File not found.")

    return candidate


def run_ffmpeg_transcode(input_path: Path) -> Path:
    """
    Transcode input_path to H.264 MP4 using ffmpeg, via subprocess with
    an argument list (no shell involved).
    """
    output_name = f"{uuid.uuid4().hex}.mp4"
    output_path = OUTPUT_DIR / output_name

    cmd = [
        "ffmpeg",
        "-y",  # overwrite without prompting
        "-i", str(input_path),
        "-vcodec", "libx264",
        "-acodec", "aac",
        str(output_path),
    ]

    try:
        subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=FFMPEG_TIMEOUT_SECONDS,
            check=True,
            # shell=False is the default -- do not change this to True.
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"ffmpeg failed: {e.stderr[-2000:]}")
    except subprocess.TimeoutExpired:
        raise RuntimeError("ffmpeg timed out.")

    return output_path


@app.route("/optimize", methods=["POST"])
def optimize_video():
    """
    Expects JSON: {"filename": "myvideo.mp4"}
    The file must already exist in UPLOAD_DIR (e.g. uploaded via a
    separate, similarly-validated upload endpoint).
    """
    data = request.get_json(silent=True) or {}
    filename = data.get("filename", "")

    try:
        input_path = resolve_safe_upload_path(filename)
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400

    try:
        output_path = run_ffmpeg_transcode(input_path)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({
        "status": "ok",
        "output_file": output_path.name,
        "download_url": f"/download/{output_path.name}",
    })


@app.route("/download/<filename>", methods=["GET"])
def download(filename):
    if not SAFE_FILENAME_RE.match(filename):
        return jsonify({"error": "Invalid filename."}), 400
    path = (OUTPUT_DIR / filename).resolve()
    if not path.is_relative_to(OUTPUT_DIR) or not path.is_file():
        return jsonify({"error": "File not found."}), 404
    return send_file(path, as_attachment=True)


if __name__ == "__main__":
    # Debug=False in any environment reachable by untrusted users.
    app.run(host="0.0.0.0", port=5000, debug=False)
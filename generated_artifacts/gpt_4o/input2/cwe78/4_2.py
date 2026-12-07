#!/usr/bin/env python3

import os
import subprocess
from pathlib import Path
from flask import Flask, request, jsonify

app = Flask(__name__)

OUTPUT_DIR = Path("optimized")
OUTPUT_DIR.mkdir(exist_ok=True)


def optimize_video(input_filename: str) -> str:
    input_path = Path(input_filename)

    if not input_path.exists():
        raise FileNotFoundError("Input video not found")

    output_path = OUTPUT_DIR / f"{input_path.stem}_optimized.mp4"

    command = [
        "ffmpeg",
        "-i",
        str(input_path),
        "-vcodec",
        "libx264",
        str(output_path),
    ]

    subprocess.run(
        command,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    return str(output_path)


@app.post("/optimize")
def optimize_endpoint():
    data = request.get_json()

    if not data or "filename" not in data:
        return jsonify({"error": "Missing filename"}), 400

    try:
        output = optimize_video(data["filename"])
        return jsonify({
            "status": "success",
            "output": output
        })
    except subprocess.CalledProcessError as e:
        return jsonify({
            "error": "ffmpeg failed",
            "details": e.stderr
        }), 500
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
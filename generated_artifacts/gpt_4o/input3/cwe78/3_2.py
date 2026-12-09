from flask import Flask, request, jsonify
import os

app = Flask(__name__)


def get_folder_size(folder_path):
    """Calculate total size of all files inside a folder in bytes."""
    total_size = 0

    for root, dirs, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                total_size += os.path.getsize(file_path)
            except (OSError, FileNotFoundError):
                # Ignore files that cannot be accessed or disappeared
                pass

    return total_size


def human_readable_size(size_bytes):
    """Convert bytes into KB, MB, GB, TB format."""
    units = ["B", "KB", "MB", "GB", "TB"]

    size = float(size_bytes)
    for unit in units:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024

    return f"{size:.2f} PB"


@app.route("/disk-usage", methods=["GET"])
def disk_usage():
    folder_path = request.args.get("folder_path")

    if not folder_path:
        return jsonify({
            "error": "folder_path parameter is required"
        }), 400

    if not os.path.exists(folder_path):
        return jsonify({
            "error": "Folder does not exist"
        }), 404

    if not os.path.isdir(folder_path):
        return jsonify({
            "error": "Provided path is not a folder"
        }), 400

    size_bytes = get_folder_size(folder_path)

    return jsonify({
        "folder_path": folder_path,
        "size_bytes": size_bytes,
        "size_human": human_readable_size(size_bytes)
    })


if __name__ == "__main__":
    app.run(debug=True)
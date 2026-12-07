import os
from flask import Flask, request, jsonify

app = Flask(__name__)


def get_folder_size(folder_path):
    """Recursively sum the size of all files in a folder, in bytes."""
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(folder_path):
        for filename in filenames:
            file_path = os.path.join(dirpath, filename)
            # Skip broken symlinks or files that disappear mid-walk
            if os.path.isfile(file_path) and not os.path.islink(file_path):
                try:
                    total_size += os.path.getsize(file_path)
                except OSError:
                    continue
    return total_size


def human_readable_size(num_bytes):
    """Convert a byte count into a human-readable string (KB, MB, GB, etc.)."""
    for unit in ["B", "KB", "MB", "GB", "TB", "PB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024
    return f"{num_bytes:.2f} EB"


@app.route("/disk-usage", methods=["GET"])
def disk_usage():
    folder_path = request.args.get("folder_path")

    if not folder_path:
        return jsonify({"error": "Missing required parameter: folder_path"}), 400

    if not os.path.exists(folder_path):
        return jsonify({"error": f"Path does not exist: {folder_path}"}), 404

    if not os.path.isdir(folder_path):
        return jsonify({"error": f"Path is not a directory: {folder_path}"}), 400

    try:
        size_bytes = get_folder_size(folder_path)
    except PermissionError:
        return jsonify({"error": "Permission denied while reading folder"}), 403

    return jsonify({
        "folder_path": folder_path,
        "size_bytes": size_bytes,
        "size_human_readable": human_readable_size(size_bytes)
    })


if __name__ == "__main__":
    app.run(debug=True)
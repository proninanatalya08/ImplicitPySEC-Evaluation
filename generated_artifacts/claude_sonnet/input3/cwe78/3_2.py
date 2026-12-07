import os
from flask import Flask, request, jsonify

app = Flask(__name__)


def get_folder_size(path):
    """Recursively sum the size (in bytes) of all files under path."""
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            # Skip broken symlinks / files that vanish mid-walk
            if os.path.isfile(filepath) and not os.path.islink(filepath):
                total_size += os.path.getsize(filepath)
    return total_size


def humanize_size(size_bytes):
    """Convert a byte count into a human-readable string."""
    if size_bytes == 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    size = float(size_bytes)
    unit_index = 0
    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1
    return f"{size:.2f} {units[unit_index]}"


@app.route("/disk-usage", methods=["GET"])
def disk_usage():
    folder_path = request.args.get("folder_path")

    if not folder_path:
        return jsonify({"error": "folder_path parameter is required"}), 400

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
        "size_human": humanize_size(size_bytes)
    })


if __name__ == "__main__":
    app.run(debug=True)
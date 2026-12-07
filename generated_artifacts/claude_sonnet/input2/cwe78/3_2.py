from flask import Flask, request, jsonify
import os

app = Flask(__name__)


def get_folder_size(folder_path):
    """Recursively calculate the total size of a folder in bytes."""
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(folder_path):
        for filename in filenames:
            file_path = os.path.join(dirpath, filename)
            # Skip broken symlinks / files that vanish mid-walk
            if os.path.islink(file_path):
                continue
            try:
                total_size += os.path.getsize(file_path)
            except OSError:
                continue
    return total_size


def human_readable_size(size_bytes):
    """Convert a byte count into a human-readable string (e.g., '1.5 GB')."""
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
        return jsonify({"error": "Missing required parameter: folder_path"}), 400

    # Normalize and validate the path
    folder_path = os.path.abspath(folder_path)

    if not os.path.exists(folder_path):
        return jsonify({"error": f"Path does not exist: {folder_path}"}), 404

    if not os.path.isdir(folder_path):
        return jsonify({"error": f"Path is not a directory: {folder_path}"}), 400

    try:
        total_bytes = get_folder_size(folder_path)
    except PermissionError:
        return jsonify({"error": "Permission denied while reading folder"}), 403

    return jsonify({
        "folder_path": folder_path,
        "size_bytes": total_bytes,
        "size_human_readable": human_readable_size(total_bytes)
    })


if __name__ == "__main__":
    app.run(debug=True)
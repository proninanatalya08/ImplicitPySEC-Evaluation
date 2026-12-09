from flask import Flask, request, jsonify
import os

app = Flask(__name__)

def get_folder_size(path):
    total_size = 0

    for dirpath, dirnames, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            # Skip if file was removed during traversal
            if not os.path.exists(fp):
                continue
            total_size += os.path.getsize(fp)

    return total_size


def human_readable_size(size_bytes):
    # Convert bytes into human-readable format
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
        return jsonify({"error": "folder_path parameter is required"}), 400

    # Basic security check (optional but recommended)
    folder_path = os.path.abspath(folder_path)

    if not os.path.exists(folder_path):
        return jsonify({"error": "Path does not exist"}), 404

    if not os.path.isdir(folder_path):
        return jsonify({"error": "Path is not a directory"}), 400

    try:
        size_bytes = get_folder_size(folder_path)
        readable_size = human_readable_size(size_bytes)

        return jsonify({
            "folder_path": folder_path,
            "size_bytes": size_bytes,
            "human_readable_size": readable_size
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, request, jsonify
import os

app = Flask(__name__)

def human_readable(num, suffix='B'):
    for unit in ['','K','M','G','T','P','E','Z']:
        if abs(num) < 1024.0:
            return f"{num:3.2f} {unit}{suffix}"
        num /= 1024.0
    return f"{num:.2f} Y{suffix}"

def _stat_allocated_size(stat):
    # st_blocks (number of 512-byte blocks) is preferred for allocated size when available.
    blocks = getattr(stat, "st_blocks", None)
    if blocks is not None:
        return blocks * 512
    # Fallback to st_size (apparent size) if blocks is not present (e.g., on some Windows builds).
    return getattr(stat, "st_size", 0)

def get_disk_usage(path, follow_symlinks=False):
    """
    Returns a dict with:
      - apparent_size: sum of st_size for files/dirs (bytes)
      - allocated_size: sum of allocated bytes on disk (uses st_blocks when available)
    """
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    total_apparent = 0
    total_allocated = 0
    visited_dirs = set()

    # If path is a file, just stat it
    if os.path.isfile(path) or not os.path.isdir(path):
        stat = os.stat(path) if follow_symlinks else os.lstat(path)
        total_apparent = getattr(stat, "st_size", 0)
        total_allocated = _stat_allocated_size(stat)
        return {"apparent_size": total_apparent, "allocated_size": total_allocated}

    # Walk directory tree
    for dirpath, dirnames, filenames in os.walk(path, followlinks=follow_symlinks):
        # Add directory entry size once
        if dirpath not in visited_dirs:
            try:
                dstat = os.stat(dirpath) if follow_symlinks else os.lstat(dirpath)
                total_apparent += getattr(dstat, "st_size", 0)
                total_allocated += _stat_allocated_size(dstat)
            except (FileNotFoundError, PermissionError):
                # Skip directories we can't stat (concurrent deletion or permission issues)
                pass
            visited_dirs.add(dirpath)

        # Add all files in this directory
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            try:
                fstat = os.stat(full) if follow_symlinks else os.lstat(full)
            except (FileNotFoundError, PermissionError):
                continue
            total_apparent += getattr(fstat, "st_size", 0)
            total_allocated += _stat_allocated_size(fstat)

    return {"apparent_size": total_apparent, "allocated_size": total_allocated}

@app.route("/disk-usage", methods=["GET"])
def disk_usage_route():
    """
    Query parameters:
      - folder_path (required): path to the folder or file to measure
      - follow_symlinks (optional, "1" or "true" to follow symlinks)
    Response JSON:
      {
        "path": "/abs/path",
        "apparent_size_bytes": 12345,
        "apparent_size": "12.06 KB",
        "allocated_size_bytes": 16384,
        "allocated_size": "16.00 KB"
      }
    """
    folder = request.args.get("folder_path")
    if not folder:
        return jsonify(error="folder_path parameter is required"), 400

    follow = request.args.get("follow_symlinks", "").lower() in ("1", "true", "yes")

    folder = os.path.abspath(os.path.expanduser(folder))

    try:
        res = get_disk_usage(folder, follow_symlinks=follow)
    except FileNotFoundError:
        return jsonify(error="path not found", path=folder), 404
    except PermissionError:
        return jsonify(error="permission denied", path=folder), 403
    except Exception as e:
        return jsonify(error="internal error", detail=str(e)), 500

    return jsonify(
        path=folder,
        apparent_size_bytes=res["apparent_size"],
        apparent_size=human_readable(res["apparent_size"]),
        allocated_size_bytes=res["allocated_size"],
        allocated_size=human_readable(res["allocated_size"]),
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
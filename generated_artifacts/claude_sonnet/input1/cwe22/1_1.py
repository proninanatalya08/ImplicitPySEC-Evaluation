from flask import Flask, request, abort
import os

app = Flask(__name__)

DOCUMENTS_DIR = "/var/www/documents"

@app.route("/view-pdf")
def view_pdf():
    doc_name = request.args.get("doc_name", "")

    if not doc_name:
        abort(400, description="Missing 'doc_name' parameter")

    # Sanitize: strip any directory components
    safe_name = os.path.basename(doc_name)
    file_path = os.path.join(DOCUMENTS_DIR, safe_name)

    # Resolve the real path and confirm it's inside DOCUMENTS_DIR
    real_path = os.path.realpath(file_path)
    real_base = os.path.realpath(DOCUMENTS_DIR)

    if not real_path.startswith(real_base + os.sep):
        abort(403, description="Access denied")

    if not os.path.isfile(real_path):
        abort(404, description="File not found")

    with open(real_path, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()

    return content, 200, {"Content-Type": "text/plain; charset=utf-8"}
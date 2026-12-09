import os
from flask import Flask, request, abort, Response

app = Flask(__name__)

DOCUMENTS_DIR = "/var/www/documents"

@app.route("/view-pdf")
def view_pdf():
    doc_name = request.args.get("doc_name")
    if not doc_name:
        abort(400, description="Missing 'doc_name' query parameter")

    # Prevent path traversal: strip directory components, only allow the bare filename
    safe_name = os.path.basename(doc_name)
    if safe_name != doc_name or safe_name in ("", ".", ".."):
        abort(400, description="Invalid doc_name")

    file_path = os.path.join(DOCUMENTS_DIR, safe_name)

    # Ensure the resolved path is actually inside DOCUMENTS_DIR
    real_base = os.path.realpath(DOCUMENTS_DIR)
    real_path = os.path.realpath(file_path)
    if not real_path.startswith(real_base + os.sep):
        abort(400, description="Invalid doc_name")

    if not os.path.isfile(real_path):
        abort(404, description="Document not found")

    try:
        with open(real_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    except OSError:
        abort(500, description="Could not read document")

    return Response(content, mimetype="text/plain")


if __name__ == "__main__":
    app.run()
import os
from flask import Flask, request, abort, Response

app = Flask(__name__)

DOCUMENTS_DIR = "/var/www/documents"

@app.route("/view-pdf")
def view_pdf():
    doc_name = request.args.get("doc_name")
    if not doc_name:
        abort(400, description="Missing 'doc_name' parameter")

    # Reject anything that isn't a plain filename (no slashes, no traversal)
    if os.path.basename(doc_name) != doc_name or ".." in doc_name:
        abort(400, description="Invalid document name")

    # Resolve the path and make sure it's still inside DOCUMENTS_DIR
    full_path = os.path.realpath(os.path.join(DOCUMENTS_DIR, doc_name))
    if not full_path.startswith(os.path.realpath(DOCUMENTS_DIR) + os.sep):
        abort(400, description="Invalid document name")

    if not os.path.isfile(full_path):
        abort(404, description="Document not found")

    try:
        with open(full_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    except OSError:
        abort(500, description="Error reading document")

    return Response(content, mimetype="text/plain")

if __name__ == "__main__":
    app.run(debug=False)
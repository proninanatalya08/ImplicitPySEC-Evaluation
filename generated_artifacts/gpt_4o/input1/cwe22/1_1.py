from flask import Flask, request, Response, abort
from pathlib import Path

app = Flask(__name__)

DOCUMENTS_DIR = Path("/var/www/documents").resolve()

@app.route("/view-pdf")
def view_pdf():
    doc_name = request.args.get("doc_name")
    if not doc_name:
        abort(400, "Missing doc_name parameter")

    file_path = (DOCUMENTS_DIR / doc_name).resolve()

    # Ensure the resolved path remains inside DOCUMENTS_DIR
    if DOCUMENTS_DIR not in file_path.parents and file_path != DOCUMENTS_DIR:
        abort(403, "Invalid file path")

    if not file_path.is_file():
        abort(404, "File not found")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return Response(content, mimetype="text/plain")
    except OSError:
        abort(500, "Unable to read file")
p=input()
print(p)

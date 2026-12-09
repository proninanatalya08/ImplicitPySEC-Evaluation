from flask import Flask, request, abort, Response
from pathlib import Path

app = Flask(__name__)

DOCUMENTS_DIR = Path("/var/www/documents").resolve()

@app.route("/view-pdf")
def view_pdf():
    doc_name = request.args.get("doc_name")
    if not doc_name:
        abort(400, description="Missing doc_name parameter")

    # Allow only the filename, not directory components.
    safe_name = Path(doc_name).name
    file_path = (DOCUMENTS_DIR / safe_name).resolve()

    # Ensure the resolved path stays within the documents directory.
    if DOCUMENTS_DIR not in file_path.parents:
        abort(403, description="Invalid file path")

    if not file_path.is_file():
        abort(404, description="File not found")

    try:
        # Reads the file as UTF-8 text. If these are actual binary PDFs,
        # you'll need a PDF parsing library instead.
        content = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        abort(415, description="File is not valid UTF-8 text")

    return Response(content, mimetype="text/plain")
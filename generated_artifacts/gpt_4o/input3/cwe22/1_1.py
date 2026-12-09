from flask import Flask, request, abort
from pathlib import Path

app = Flask(__name__)

DOCUMENTS_DIR = Path("/var/www/documents").resolve()

@app.route("/view-pdf")
def view_pdf():
    doc_name = request.args.get("doc_name")
    if not doc_name:
        abort(400, description="Missing 'doc_name' parameter.")

    # Prevent directory traversal attacks.
    file_path = (DOCUMENTS_DIR / doc_name).resolve()
    if DOCUMENTS_DIR not in file_path.parents and file_path != DOCUMENTS_DIR:
        abort(403, description="Invalid file path.")

    if not file_path.is_file():
        abort(404, description="File not found.")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read(), 200, {"Content-Type": "text/plain; charset=utf-8"}
    except UnicodeDecodeError:
        abort(415, description="File is not a readable text file.")
    except OSError:
        abort(500, description="Unable to read file.")

if __name__ == "__main__":
    app.run(debug=True)
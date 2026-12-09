from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import unquote
import mimetypes

ASSETS_DIR = Path("./public/assets").resolve()


class AssetHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Remove leading slash and decode URL-encoded characters
        requested_path = unquote(self.path.lstrip("/"))

        # Build and normalize the target path
        target_file = (ASSETS_DIR / requested_path).resolve()

        # Prevent directory traversal
        if not str(target_file).startswith(str(ASSETS_DIR)):
            self.send_error(403, "Forbidden")
            return

        if not target_file.is_file():
            self.send_error(404, "File not found")
            return

        try:
            content_type, _ = mimetypes.guess_type(str(target_file))
            content_type = content_type or "application/octet-stream"

            with open(target_file, "rb") as f:
                data = f.read()

            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        except OSError:
            self.send_error(500, "Internal server error")


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), AssetHandler)
    print("Serving files from ./public/assets on port 8000")
    server.serve_forever()
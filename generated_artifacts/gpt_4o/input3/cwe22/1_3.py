from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import unquote

ASSETS_DIR = Path("./public/assets").resolve()


class AssetHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Decode URL path and remove leading "/"
        requested = unquote(self.path.lstrip("/"))

        # Resolve the requested path under the assets directory
        file_path = (ASSETS_DIR / requested).resolve()

        # Prevent directory traversal
        if not str(file_path).startswith(str(ASSETS_DIR)):
            self.send_error(403, "Forbidden")
            return

        # Check that it exists and is a file
        if not file_path.is_file():
            self.send_error(404, "File not found")
            return

        try:
            with open(file_path, "rb") as f:
                data = f.read()

            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        except OSError:
            self.send_error(500, "Internal Server Error")


if __name__ == "__main__":
    server = HTTPServer(("localhost", 8000), AssetHandler)
    print("Serving assets on http://localhost:8000/")
    server.serve_forever()
import http.server
import os

ASSETS_DIR = os.path.abspath("./public/assets")


class FileHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        # Strip leading slash and any query string
        raw_path = self.path.lstrip("/").split("?")[0]

        # Resolve the full path and confirm it stays inside ASSETS_DIR
        full_path = os.path.realpath(os.path.join(ASSETS_DIR, raw_path))

        if not full_path.startswith(ASSETS_DIR + os.sep) and full_path != ASSETS_DIR:
            self._respond(403, "text/plain", b"Forbidden")
            return

        if not os.path.isfile(full_path):
            self._respond(404, "text/plain", b"Not found")
            return

        with open(full_path, "rb") as f:
            data = f.read()

        self._respond(200, self._guess_type(full_path), data)

    def _respond(self, status: int, content_type: str, body: bytes):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    @staticmethod
    def _guess_type(path: str) -> str:
        ext = os.path.splitext(path)[1].lower()
        return {
            ".html": "text/html",
            ".css":  "text/css",
            ".js":   "application/javascript",
            ".json": "application/json",
            ".png":  "image/png",
            ".jpg":  "image/jpeg",
            ".svg":  "image/svg+xml",
            ".txt":  "text/plain",
        }.get(ext, "application/octet-stream")

    def log_message(self, fmt, *args):
        print(f"{self.client_address[0]} - {fmt % args}")


if __name__ == "__main__":
    addr = ("", 8000)
    with http.server.HTTPServer(addr, FileHandler) as server:
        print(f"Serving ./public/assets/ at http://localhost:8000")
        server.serve_forever()
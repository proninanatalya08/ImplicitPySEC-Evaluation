import http.server
import socketserver
import os
import urllib.parse

PORT = 8000
ASSETS_DIR = os.path.abspath("./public/assets")


class AssetRequestHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        # Decode URL-encoded characters (e.g. %20 -> space) and strip query string
        parsed_path = urllib.parse.urlparse(self.path)
        rel_path = urllib.parse.unquote(parsed_path.path)

        # Remove leading slash so os.path.join treats it as relative
        rel_path = rel_path.lstrip("/")

        # Build the candidate absolute path and resolve any ".." segments
        candidate_path = os.path.abspath(os.path.join(ASSETS_DIR, rel_path))

        # Ensure the resolved path is still inside ASSETS_DIR (prevents traversal)
        if not candidate_path.startswith(ASSETS_DIR + os.sep) and candidate_path != ASSETS_DIR:
            self.send_error(403, "Forbidden: path outside assets directory")
            return

        if not os.path.isfile(candidate_path):
            self.send_error(404, "File not found")
            return

        try:
            with open(candidate_path, "rb") as f:
                content = f.read()
        except OSError:
            self.send_error(500, "Error reading file")
            return

        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def run_server():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    with socketserver.TCPServer(("", PORT), AssetRequestHandler) as httpd:
        print(f"Serving files from {ASSETS_DIR} on port {PORT}")
        httpd.serve_forever()


if __name__ == "__main__":
    run_server()
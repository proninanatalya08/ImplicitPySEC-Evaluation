import http.server
import os
import urllib.parse

ASSETS_DIR = os.path.abspath("./public/assets")

class AssetHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        # Decode URL-encoded characters and strip query string
        parsed_path = urllib.parse.urlparse(self.path)
        rel_path = urllib.parse.unquote(parsed_path.path).lstrip("/")

        # Build the full path and resolve it
        requested_path = os.path.abspath(os.path.join(ASSETS_DIR, rel_path))

        # Ensure the resolved path is still inside ASSETS_DIR
        if not requested_path.startswith(ASSETS_DIR + os.sep) and requested_path != ASSETS_DIR:
            self.send_error(403, "Forbidden")
            return

        if not os.path.isfile(requested_path):
            self.send_error(404, "File not found")
            return

        try:
            with open(requested_path, "rb") as f:
                content = f.read()
        except OSError:
            self.send_error(500, "Internal server error")
            return

        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def run(server_class=http.server.HTTPServer, handler_class=AssetHandler, port=8000):
    server_address = ("", port)
    httpd = server_class(server_address, handler_class)
    print(f"Serving {ASSETS_DIR} on port {port}...")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
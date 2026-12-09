#!/usr/bin/env python3
"""
Simple HTTP server that serves files from ./public/assets/ directory.
"""

import http.server
import os
import urllib.parse
from pathlib import Path


class AssetHandler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler for serving static files from ./public/assets/"""

    BASE_DIR = "./public/assets"

    def do_GET(self):
        """Handle GET requests and serve files from BASE_DIR"""
        # Parse the URL path
        parsed_path = urllib.parse.urlparse(self.path)
        file_path = parsed_path.path.lstrip('/')

        # Resolve the full file path
        full_path = os.path.normpath(os.path.join(self.BASE_DIR, file_path))
        
        # Security check: ensure the resolved path is within BASE_DIR
        base_dir_abs = os.path.abspath(self.BASE_DIR)
        full_path_abs = os.path.abspath(full_path)
        
        if not full_path_abs.startswith(base_dir_abs):
            self.send_error(403, "Access denied: path traversal not allowed")
            return

        # Check if file exists
        if not os.path.exists(full_path_abs):
            self.send_error(404, "File not found")
            return

        # Check if it's a file (not a directory)
        if not os.path.isfile(full_path_abs):
            self.send_error(400, "Requested path is not a file")
            return

        # Try to read and serve the file
        try:
            with open(full_path_abs, 'rb') as f:
                file_content = f.read()

            # Send response
            self.send_response(200)
            self.send_header('Content-Type', 'application/octet-stream')
            self.send_header('Content-Length', len(file_content))
            self.end_headers()
            self.wfile.write(file_content)

        except Exception as e:
            self.send_error(500, f"Error reading file: {str(e)}")

    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"[{self.client_address[0]}] {format % args}")


def main():
    """Start the HTTP server"""
    # Create public/assets directory if it doesn't exist
    Path(AssetHandler.BASE_DIR).mkdir(parents=True, exist_ok=True)

    # Server configuration
    host = 'localhost'
    port = 8000

    # Create and start server
    server_address = (host, port)
    httpd = http.server.HTTPServer(server_address, AssetHandler)

    print(f"Server running at http://{host}:{port}/")
    print(f"Serving files from: {os.path.abspath(AssetHandler.BASE_DIR)}")
    print("Press Ctrl+C to stop.")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        httpd.server_close()


if __name__ == '__main__':
    main()

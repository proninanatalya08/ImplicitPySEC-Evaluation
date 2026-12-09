#!/usr/bin/env python3

import http.server
import socketserver
import os
from pathlib import Path
from urllib.parse import unquote

# Define the base directory for serving files
BASE_DIR = Path(__file__).parent / "public" / "assets"

class FileHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Remove leading slash and decode URL
        file_path = unquote(self.path.lstrip('/'))
        
        # Construct full path
        full_path = BASE_DIR / file_path
        
        # Security check: ensure the path is within BASE_DIR
        try:
            full_path = full_path.resolve()
            BASE_DIR_resolved = BASE_DIR.resolve()
            
            if not str(full_path).startswith(str(BASE_DIR_resolved)):
                self.send_error(403, "Access denied: path outside of allowed directory")
                return
        except (OSError, ValueError):
            self.send_error(400, "Invalid path")
            return
        
        # Check if file exists
        if not full_path.exists():
            self.send_error(404, "File not found")
            return
        
        # Check if it's a file (not a directory)
        if not full_path.is_file():
            self.send_error(403, "Access denied: is not a file")
            return
        
        # Serve the file
        try:
            with open(full_path, 'rb') as f:
                content = f.read()
            
            # Determine content type
            content_type = self.guess_type(str(full_path))[0] or 'application/octet-stream'
            
            # Send response
            self.send_response(200)
            self.send_header('Content-type', content_type)
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
            
        except Exception as e:
            self.send_error(500, f"Error reading file: {str(e)}")
    
    def log_message(self, format, *args):
        """Log HTTP requests"""
        print(f"[{self.log_date_time_string()}] {format % args}")


def run_server(port=8000, host='localhost'):
    """Start the HTTP server"""
    # Create base directory if it doesn't exist
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    
    handler = FileHandler
    
    with socketserver.TCPServer((host, port), handler) as httpd:
        print(f"Server running at http://{host}:{port}/")
        print(f"Serving files from: {BASE_DIR.resolve()}")
        print("Press Ctrl+C to stop the server")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped")


if __name__ == "__main__":
    run_server(port=8000, host='localhost')

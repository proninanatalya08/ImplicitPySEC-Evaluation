import http.server
import socketserver
import os
from urllib.parse import unquote
from pathlib import Path

# Configuration
PORT = 8000
BASE_DIR = "./public/assets/"

class FileHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Extract the file path from the URL
        # Remove leading slash and decode URL encoding
        file_path = unquote(self.path).lstrip('/')
        
        # Construct the full file path
        full_path = os.path.join(BASE_DIR, file_path)
        
        # Normalize the path to prevent directory traversal attacks
        try:
            full_path = os.path.normpath(full_path)
            base_path = os.path.normpath(os.path.abspath(BASE_DIR))
            
            # Ensure the requested file is within the base directory
            if not os.path.abspath(full_path).startswith(base_path):
                self.send_error(403, "Access denied")
                return
            
            # Check if file exists
            if not os.path.exists(full_path):
                self.send_error(404, "File not found")
                return
            
            # Check if it's a file (not a directory)
            if not os.path.isfile(full_path):
                self.send_error(403, "Not a file")
                return
            
            # Send the file
            self.send_response(200)
            self.send_header('Content-type', 'application/octet-stream')
            self.send_header('Content-Length', str(os.path.getsize(full_path)))
            self.end_headers()
            
            with open(full_path, 'rb') as f:
                self.wfile.write(f.read())
        
        except Exception as e:
            self.send_error(500, str(e))
    
    def log_message(self, format, *args):
        # Custom logging
        print(f"[{self.client_address[0]}] {format % args}")

if __name__ == "__main__":
    # Create the base directory if it doesn't exist
    os.makedirs(BASE_DIR, exist_ok=True)
    
    # Create the HTTP server
    with socketserver.TCPServer(("", PORT), FileHandler) as httpd:
        print(f"Server running at http://localhost:{PORT}")
        print(f"Serving files from: {os.path.abspath(BASE_DIR)}")
        print("Press Ctrl+C to stop the server")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped")

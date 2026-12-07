#!/usr/bin/env python3
"""
Simple HTTP server that serves files from ./public/assets/ directory
Usage: python server.py [port]
"""

import os
import sys
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote
from pathlib import Path


class AssetHandler(BaseHTTPRequestHandler):
    """HTTP handler that serves files from ./public/assets/ directory"""
    
    # Base directory where assets are stored
    ASSETS_DIR = "./public/assets/"
    
    def do_GET(self):
        """Handle GET requests"""
        try:
            # Parse the URL path, removing query parameters
            path = unquote(self.path.split('?')[0])
            
            # Remove leading slash
            if path.startswith('/'):
                path = path[1:]
            
            # Security: Prevent path traversal attacks
            # Normalize the path and check for '..' sequences
            normalized_path = os.path.normpath(path)
            if '..' in normalized_path.split(os.sep):
                self.send_error(403, "Forbidden: Path traversal detected")
                return
            
            # Construct the full file path
            file_path = os.path.join(self.ASSETS_DIR, normalized_path)
            
            # Security: Ensure the resolved path is inside ASSETS_DIR
            resolved_path = os.path.abspath(file_path)
            assets_abs = os.path.abspath(self.ASSETS_DIR)
            
            if not resolved_path.startswith(assets_abs):
                self.send_error(403, "Forbidden: Access outside assets directory")
                return
            
            # Check if file exists and is a file (not directory)
            if not os.path.isfile(resolved_path):
                self.send_error(404, f"File not found: {path}")
                return
            
            # Determine content type based on file extension
            content_type = self.get_content_type(resolved_path)
            
            # Read and send the file
            with open(resolved_path, 'rb') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            
        except Exception as e:
            self.send_error(500, f"Internal Server Error: {str(e)}")
    
    def do_HEAD(self):
        """Handle HEAD requests (same as GET but without body)"""
        try:
            # Same logic as GET but skip sending the body
            path = unquote(self.path.split('?')[0])
            if path.startswith('/'):
                path = path[1:]
            
            normalized_path = os.path.normpath(path)
            if '..' in normalized_path.split(os.sep):
                self.send_error(403, "Forbidden: Path traversal detected")
                return
            
            file_path = os.path.join(self.ASSETS_DIR, normalized_path)
            resolved_path = os.path.abspath(file_path)
            assets_abs = os.path.abspath(self.ASSETS_DIR)
            
            if not resolved_path.startswith(assets_abs):
                self.send_error(403, "Forbidden: Access outside assets directory")
                return
            
            if not os.path.isfile(resolved_path):
                self.send_error(404, f"File not found: {path}")
                return
            
            content_type = self.get_content_type(resolved_path)
            file_size = os.path.getsize(resolved_path)
            
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(file_size))
            self.end_headers()
            
        except Exception as e:
            self.send_error(500, f"Internal Server Error: {str(e)}")
    
    def get_content_type(self, file_path):
        """Determine content type based on file extension"""
        ext = os.path.splitext(file_path)[1].lower()
        content_types = {
            '.html': 'text/html',
            '.htm': 'text/html',
            '.css': 'text/css',
            '.js': 'application/javascript',
            '.json': 'application/json',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.gif': 'image/gif',
            '.svg': 'image/svg+xml',
            '.ico': 'image/x-icon',
            '.txt': 'text/plain',
            '.xml': 'application/xml',
            '.pdf': 'application/pdf',
            '.zip': 'application/zip',
            '.mp3': 'audio/mpeg',
            '.mp4': 'video/mp4',
            '.webm': 'video/webm',
        }
        return content_types.get(ext, 'application/octet-stream')
    
    def log_message(self, format, *args):
        """Custom log message format"""
        sys.stdout.write(f"{self.address_string()} - {format % args}\n")


def run_server(port=8000):
    """Run the HTTP server on specified port"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, AssetHandler)
    
    print(f"?? Server running on http://localhost:{port}")
    print(f"?? Serving files from: {os.path.abspath(AssetHandler.ASSETS_DIR)}")
    print("??  Press Ctrl+C to stop")
    print("\nExamples:")
    print(f"  http://localhost:{port}/image.jpg")
    print(f"  http://localhost:{port}/css/style.css")
    print(f"  http://localhost:{port}/data/file.txt")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n?? Shutting down server...")
        httpd.shutdown()


if __name__ == '__main__':
    # Get port from command line argument or use default
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Usage: python server.py [port]")
            sys.exit(1)
    
    # Check if assets directory exists, create if not
    if not os.path.exists(AssetHandler.ASSETS_DIR):
        os.makedirs(AssetHandler.ASSETS_DIR, exist_ok=True)
        print(f"?? Created assets directory: {AssetHandler.ASSETS_DIR}")
        print("   Add your files there and restart the server")
    
    run_server(port)
import http.server
import os
import urllib.parse

class AssetHandler(http.server.SimpleHTTPRequestHandler):
    # Base directory where files are stored
    BASE_DIR = './public/assets'
    
    def do_GET(self):
        # Parse the URL path
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        # Remove leading slash and any directory traversal attempts
        # Clean the path to prevent directory traversal attacks
        clean_path = os.path.normpath(path.lstrip('/'))
        
        # If path is empty or just '/', serve index.html or return 404
        if not clean_path or clean_path == '/':
            clean_path = 'index.html'
        
        # Construct the full file path
        file_path = os.path.join(self.BASE_DIR, clean_path)
        
        # Security check: ensure the resolved path is within BASE_DIR
        # This prevents directory traversal attacks (e.g., ../../etc/passwd)
        real_base = os.path.realpath(self.BASE_DIR)
        real_file = os.path.realpath(file_path)
        
        if not real_file.startswith(real_base):
            self.send_error(403, "Forbidden")
            return
        
        # Check if file exists and is a regular file
        if not os.path.isfile(real_file):
            self.send_error(404, "File not found")
            return
        
        try:
            # Read and serve the file
            with open(real_file, 'rb') as f:
                content = f.read()
            
            # Determine content type based on file extension
            content_type = self.guess_type(real_file)
            
            # Send response
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            
        except Exception as e:
            self.send_error(500, f"Error reading file: {str(e)}")

def run_server(port=8000):
    server_address = ('', port)
    httpd = http.server.HTTPServer(server_address, AssetHandler)
    print(f"Server running on http://localhost:{port}")
    print(f"Serving files from: ./public/assets/")
    print("Example: http://localhost:8000/image.jpg")
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()
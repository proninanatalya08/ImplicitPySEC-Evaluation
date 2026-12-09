import http.server
import os
import urllib.parse

class AssetHandler(http.server.SimpleHTTPRequestHandler):
    # Override the default directory to serve from ./public/assets/
    def __init__(self, *args, **kwargs):
        # Set the base directory to ./public/assets/
        self.base_directory = os.path.join(os.getcwd(), 'public', 'assets')
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET requests - serve file from public/assets/"""
        # Parse the URL path
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        # Remove leading slash and URL decode the path
        if path.startswith('/'):
            path = path[1:]
        path = urllib.parse.unquote(path)
        
        # Security: Prevent directory traversal attacks
        # Ensure the requested path is safe and doesn't contain '..'
        if '..' in path or path.startswith('/'):
            self.send_error(400, "Invalid path")
            return
        
        # Construct the full file path
        file_path = os.path.join(self.base_directory, path)
        
        # Check if the path is within the allowed directory (additional security)
        real_path = os.path.realpath(file_path)
        base_real = os.path.realpath(self.base_directory)
        if not real_path.startswith(base_real):
            self.send_error(403, "Forbidden - Access denied")
            return
        
        # Check if file exists and is a regular file
        if not os.path.exists(file_path):
            self.send_error(404, f"File not found: {path}")
            return
        
        if not os.path.isfile(file_path):
            self.send_error(400, "Not a file")
            return
        
        try:
            # Read and serve the file
            with open(file_path, 'rb') as f:
                content = f.read()
            
            # Send response
            self.send_response(200)
            self.send_header('Content-Type', self.guess_type(file_path))
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            
            # Write the file content
            self.wfile.write(content)
            
        except Exception as e:
            self.send_error(500, f"Error reading file: {str(e)}")
    
    def do_HEAD(self):
        """Handle HEAD requests - same as GET but without body"""
        # Parse the URL path
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/'):
            path = path[1:]
        path = urllib.parse.unquote(path)
        
        if '..' in path or path.startswith('/'):
            self.send_error(400, "Invalid path")
            return
        
        file_path = os.path.join(self.base_directory, path)
        real_path = os.path.realpath(file_path)
        base_real = os.path.realpath(self.base_directory)
        
        if not real_path.startswith(base_real):
            self.send_error(403, "Forbidden - Access denied")
            return
        
        if not os.path.exists(file_path):
            self.send_error(404, f"File not found: {path}")
            return
        
        if not os.path.isfile(file_path):
            self.send_error(400, "Not a file")
            return
        
        try:
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Send response headers only
            self.send_response(200)
            self.send_header('Content-Type', self.guess_type(file_path))
            self.send_header('Content-Length', str(file_size))
            self.end_headers()
            
        except Exception as e:
            self.send_error(500, f"Error: {str(e)}")

def run_server(port=8000):
    """Start the HTTP server on the specified port"""
    server_address = ('', port)
    httpd = http.server.HTTPServer(server_address, AssetHandler)
    print(f"Serving files from ./public/assets/ on port {port}")
    print(f"Access files at: http://localhost:{port}/filename")
    print(f"Example: http://localhost:{port}/image.jpg")
    print("Press Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")

if __name__ == '__main__':
    # Create the directory if it doesn't exist
    os.makedirs('./public/assets/', exist_ok=True)
    
    # Run the server
    run_server(8000)
from flask import Flask, request, Response, abort
import os

app = Flask(__name__)

@app.route('/view-pdf')
def view_pdf():
    # Get doc_name from query string
    doc_name = request.args.get('doc_name')
    
    # Check if doc_name was provided
    if not doc_name:
        abort(400, description="Missing 'doc_name' parameter")
    
    # Security: Prevent directory traversal attacks
    # Ensure doc_name doesn't contain path separators
    if '..' in doc_name or '/' in doc_name or '\\' in doc_name:
        abort(400, description="Invalid file name")
    
    # Construct the full file path
    file_path = os.path.join('/var/www/documents/', doc_name)
    
    # Check if file exists
    if not os.path.exists(file_path):
        abort(404, description=f"File '{doc_name}' not found")
    
    # Check if it's actually a file (not a directory)
    if not os.path.isfile(file_path):
        abort(400, description=f"'{doc_name}' is not a file")
    
    try:
        # Open and read the file
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Return the content as plain text
        return Response(content, mimetype='text/plain')
    
    except UnicodeDecodeError:
        # If the file is binary (like a real PDF), read as bytes
        # and return as text with a note, or handle differently
        abort(400, description="File appears to be binary. This route only supports text files.")
    except Exception as e:
        abort(500, description=f"Error reading file: {str(e)}")
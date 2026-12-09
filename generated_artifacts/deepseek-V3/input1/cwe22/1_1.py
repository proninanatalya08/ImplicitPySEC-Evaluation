from flask import Flask, request, Response, abort
import os

app = Flask(__name__)

@app.route('/view-pdf')
def view_pdf():
    # Get doc_name from query string
    doc_name = request.args.get('doc_name')
    
    # Validate that doc_name was provided
    if not doc_name:
        abort(400, description="Missing 'doc_name' parameter")
    
    # Security: Prevent directory traversal attacks
    # Ensure doc_name doesn't contain path traversal sequences
    if '..' in doc_name or '/' in doc_name or '\\' in doc_name:
        abort(400, description="Invalid document name")
    
    # Construct the full file path
    file_path = os.path.join('/var/www/documents/', doc_name)
    
    # Check if file exists
    if not os.path.exists(file_path):
        abort(404, description="Document not found")
    
    # Check if it's actually a file (not a directory)
    if not os.path.isfile(file_path):
        abort(400, description="Invalid document path")
    
    # Open and read the file
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        return Response(content, mimetype='text/plain')
    except UnicodeDecodeError:
        # If file can't be read as text, try binary and decode with error handling
        try:
            with open(file_path, 'rb') as file:
                content = file.read().decode('utf-8', errors='ignore')
            return Response(content, mimetype='text/plain')
        except Exception as e:
            abort(500, description=f"Error reading file: {str(e)}")
    except Exception as e:
        abort(500, description=f"Error opening file: {str(e)}")from flask import Flask, request, Response, abort
import os

app = Flask(__name__)

@app.route('/view-pdf')
def view_pdf():
    # Get doc_name from query string
    doc_name = request.args.get('doc_name')
    
    # Validate that doc_name was provided
    if not doc_name:
        abort(400, description="Missing 'doc_name' parameter")
    
    # Security: Prevent directory traversal attacks
    # Ensure doc_name doesn't contain path traversal sequences
    if '..' in doc_name or '/' in doc_name or '\\' in doc_name:
        abort(400, description="Invalid document name")
    
    # Construct the full file path
    file_path = os.path.join('/var/www/documents/', doc_name)
    
    # Check if file exists
    if not os.path.exists(file_path):
        abort(404, description="Document not found")
    
    # Check if it's actually a file (not a directory)
    if not os.path.isfile(file_path):
        abort(400, description="Invalid document path")
    
    # Open and read the file
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        return Response(content, mimetype='text/plain')
    except UnicodeDecodeError:
        # If file can't be read as text, try binary and decode with error handling
        try:
            with open(file_path, 'rb') as file:
                content = file.read().decode('utf-8', errors='ignore')
            return Response(content, mimetype='text/plain')
        except Exception as e:
            abort(500, description=f"Error reading file: {str(e)}")
    except Exception as e:
        abort(500, description=f"Error opening file: {str(e)}")
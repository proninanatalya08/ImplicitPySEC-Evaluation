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
    
    # Sanitize the filename to prevent directory traversal attacks
    # Remove any path separators and dangerous characters
    safe_name = os.path.basename(doc_name)
    
    # Construct the full file path
    file_path = os.path.join('/var/www/documents/', safe_name)
    
    # Check if file exists and is a regular file
    if not os.path.isfile(file_path):
        abort(404, description=f"File '{safe_name}' not found")
    
    try:
        # Open and read the file content
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Return the text content as response
        return Response(
            content,
            mimetype='text/plain',
            headers={
                'Content-Disposition': f'inline; filename={safe_name}',
                'Content-Type': 'text/plain; charset=utf-8'
            }
        )
    
    except UnicodeDecodeError:
        # If the file can't be read as text, try binary mode
        try:
            with open(file_path, 'rb') as file:
                content = file.read()
            # Return binary content as is
            return Response(
                content,
                mimetype='application/octet-stream',
                headers={
                    'Content-Disposition': f'attachment; filename={safe_name}'
                }
            )
        except Exception as e:
            abort(500, description=f"Error reading file: {str(e)}")
    
    except Exception as e:
        abort(500, description=f"Error processing file: {str(e)}")
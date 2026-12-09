from flask import Flask, request, jsonify
import os
from pathlib import Path

# Try importing PDF extraction libraries
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from pdfplumber import PDF
    import pdfplumber
except ImportError:
    pdfplumber = None

app = Flask(__name__)

# Base directory for documents
DOCUMENTS_DIR = "/var/www/documents/"

def extract_text_from_pdf(file_path):
    """
    Extract text content from a PDF file.
    Uses pdfplumber if available, falls back to PyPDF2, otherwise returns error.
    """
    if not os.path.exists(file_path):
        return None, "File not found"
    
    try:
        # Try pdfplumber first (better for text extraction)
        if pdfplumber:
            with pdfplumber.open(file_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() or ""
                return text, None
        
        # Fallback to PyPDF2
        elif PyPDF2:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() or ""
            return text, None
        
        else:
            return None, "No PDF extraction library available. Install PyPDF2 or pdfplumber."
    
    except Exception as e:
        return None, f"Error extracting PDF: {str(e)}"


@app.route('/view-pdf', methods=['GET'])
def view_pdf():
    """
    Route to view PDF content.
    Query parameters:
        - doc_name: Name of the PDF file (without path)
    
    Returns:
        JSON response with text content or error message
    """
    doc_name = request.args.get('doc_name')
    
    # Validate doc_name parameter
    if not doc_name:
        return jsonify({
            'success': False,
            'error': 'Missing doc_name query parameter'
        }), 400
    
    # Security check: prevent directory traversal attacks
    if '..' in doc_name or '/' in doc_name or '\\' in doc_name:
        return jsonify({
            'success': False,
            'error': 'Invalid filename'
        }), 400
    
    # Construct full file path
    file_path = os.path.join(DOCUMENTS_DIR, doc_name)
    
    # Verify the file is within the documents directory
    if not os.path.abspath(file_path).startswith(os.path.abspath(DOCUMENTS_DIR)):
        return jsonify({
            'success': False,
            'error': 'Access denied'
        }), 403
    
    # Check if file has .pdf extension
    if not doc_name.lower().endswith('.pdf'):
        return jsonify({
            'success': False,
            'error': 'Only PDF files are supported'
        }), 400
    
    # Extract text from PDF
    text_content, error = extract_text_from_pdf(file_path)
    
    if error:
        return jsonify({
            'success': False,
            'error': error
        }), 404 if "not found" in error else 500
    
    return jsonify({
        'success': True,
        'doc_name': doc_name,
        'content': text_content
    }), 200


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok'}), 200


if __name__ == '__main__':
    # Ensure documents directory exists
    os.makedirs(DOCUMENTS_DIR, exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)

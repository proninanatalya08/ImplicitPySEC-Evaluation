from flask import Flask, request, jsonify
import os
import PyPDF2

app = Flask(__name__)

DOCUMENTS_DIR = "/var/www/documents/"

@app.route('/view-pdf', methods=['GET'])
def view_pdf():
    """
    Route to view PDF content.
    
    Query Parameters:
        doc_name (str): The name of the PDF file to retrieve
        
    Returns:
        JSON response with the PDF text content or an error message
    """
    doc_name = request.args.get('doc_name')
    
    # Validate doc_name parameter
    if not doc_name:
        return jsonify({'error': 'doc_name parameter is required'}), 400
    
    # Prevent directory traversal attacks
    if '..' in doc_name or '/' in doc_name:
        return jsonify({'error': 'Invalid document name'}), 400
    
    # Construct the full file path
    file_path = os.path.join(DOCUMENTS_DIR, doc_name)
    
    # Verify the file exists
    if not os.path.exists(file_path):
        return jsonify({'error': f'Document "{doc_name}" not found'}), 404
    
    # Verify the file is actually in the documents directory (security check)
    if not os.path.abspath(file_path).startswith(os.path.abspath(DOCUMENTS_DIR)):
        return jsonify({'error': 'Access denied'}), 403
    
    # Verify it's a PDF file
    if not file_path.lower().endswith('.pdf'):
        return jsonify({'error': 'Only PDF files are supported'}), 400
    
    try:
        # Extract text from PDF
        text_content = ""
        with open(file_path, 'rb') as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract text from all pages
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text_content += page.extract_text()
        
        return jsonify({
            'success': True,
            'document': doc_name,
            'content': text_content
        }), 200
    
    except PyPDF2.PdfReadError as e:
        return jsonify({'error': f'Failed to read PDF: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True)

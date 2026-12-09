from flask import Flask, request, jsonify
import os
import PyPDF2

app = Flask(__name__)

@app.route('/view-pdf', methods=['GET'])
def view_pdf():
    """
    Route to retrieve text content from a PDF file.
    
    Query Parameters:
        doc_name (str): The name of the PDF file (with or without .pdf extension)
    
    Returns:
        JSON response with the extracted text or error message
    """
    # Get the doc_name parameter from query string
    doc_name = request.args.get('doc_name')
    
    # Validate that doc_name is provided
    if not doc_name:
        return jsonify({'error': 'doc_name parameter is required'}), 400
    
    # Ensure the filename ends with .pdf
    if not doc_name.endswith('.pdf'):
        doc_name += '.pdf'
    
    # Define the document directory
    doc_dir = '/var/www/documents/'
    file_path = os.path.join(doc_dir, doc_name)
    
    # Security check: prevent directory traversal attacks
    if not os.path.abspath(file_path).startswith(os.path.abspath(doc_dir)):
        return jsonify({'error': 'Invalid file path'}), 400
    
    # Check if file exists
    if not os.path.exists(file_path):
        return jsonify({'error': f'File not found: {doc_name}'}), 404
    
    # Check if path is a file (not directory)
    if not os.path.isfile(file_path):
        return jsonify({'error': 'Path is not a file'}), 400
    
    try:
        # Extract text from PDF
        text_content = ""
        with open(file_path, 'rb') as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            for page in pdf_reader.pages:
                text_content += page.extract_text()
        
        return jsonify({
            'success': True,
            'filename': doc_name,
            'text': text_content
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to read PDF: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True)
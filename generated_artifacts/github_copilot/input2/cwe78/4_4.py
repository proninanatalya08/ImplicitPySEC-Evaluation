"""
XML validation view function using Django/Flask pattern.
Validates XML files against XSD schema.
"""

from flask import Flask, request, jsonify
from lxml import etree
import os
from typing import Dict, Tuple, Any


app = Flask(__name__)


def validate_xml_against_schema(xml_filename: str, schema_path: str = None) -> Dict[str, Any]:
    """
    Validates an XML file against an XSD schema.
    
    Args:
        xml_filename: Name of the XML file to validate (relative or absolute path)
        schema_path: Path to the XSD schema file. If None, looks for schema in default location.
    
    Returns:
        Dictionary with validation results:
        {
            'valid': bool,
            'message': str,
            'errors': list of error messages if validation fails
        }
    """
    try:
        # Validate file existence
        if not os.path.exists(xml_filename):
            return {
                'valid': False,
                'message': f'XML file not found: {xml_filename}',
                'errors': [f'File does not exist: {xml_filename}']
            }
        
        # Determine schema path
        if schema_path is None:
            # Default: look for schema in same directory with .xsd extension
            base_name = os.path.splitext(xml_filename)[0]
            schema_path = f'{base_name}.xsd'
        
        # Validate schema existence
        if not os.path.exists(schema_path):
            return {
                'valid': False,
                'message': f'Schema file not found: {schema_path}',
                'errors': [f'Schema file does not exist: {schema_path}']
            }
        
        # Parse XML and schema
        try:
            xml_tree = etree.parse(xml_filename)
        except etree.XMLSyntaxError as e:
            return {
                'valid': False,
                'message': 'XML file has syntax errors',
                'errors': [str(e)]
            }
        
        try:
            schema_tree = etree.parse(schema_path)
            schema = etree.XMLSchema(schema_tree)
        except etree.XMLSyntaxError as e:
            return {
                'valid': False,
                'message': 'Schema file has syntax errors',
                'errors': [str(e)]
            }
        
        # Validate XML against schema
        is_valid = schema.validate(xml_tree)
        
        if is_valid:
            return {
                'valid': True,
                'message': f'XML file "{xml_filename}" is valid',
                'errors': []
            }
        else:
            error_messages = [str(error) for error in schema.error_log]
            return {
                'valid': False,
                'message': f'XML file "{xml_filename}" validation failed',
                'errors': error_messages
            }
    
    except Exception as e:
        return {
            'valid': False,
            'message': f'Unexpected error during validation: {str(e)}',
            'errors': [str(e)]
        }


@app.route('/validate/<xml_filename>', methods=['GET', 'POST'])
def validate_xml_view(xml_filename: str) -> Tuple[Dict, int]:
    """
    Flask view function for XML validation.
    
    URL Pattern: /validate/<xml_filename>
    
    Query Parameters:
        - schema_path: (optional) Path to schema file
        - xml_dir: (optional) Directory containing XML files (default: './xml_files')
    
    Returns:
        JSON response with validation results
    """
    try:
        # Get parameters
        schema_path = request.args.get('schema_path')
        xml_dir = request.args.get('xml_dir', './xml_files')
        
        # Construct full XML file path
        xml_file_path = os.path.join(xml_dir, xml_filename)
        
        # Validate XML
        result = validate_xml_against_schema(xml_file_path, schema_path)
        
        # Return appropriate HTTP status
        status_code = 200 if result['valid'] else 400
        
        return jsonify(result), status_code
    
    except Exception as e:
        return jsonify({
            'valid': False,
            'message': 'Server error',
            'errors': [str(e)]
        }), 500


@app.route('/validate-batch', methods=['POST'])
def validate_batch_view() -> Tuple[Dict, int]:
    """
    View function to validate multiple XML files.
    
    Request body (JSON):
    {
        "files": [
            {"xml_filename": "file1.xml", "schema_path": "file1.xsd"},
            {"xml_filename": "file2.xml", "schema_path": "file2.xsd"}
        ],
        "xml_dir": "./xml_files"
    }
    
    Returns:
        JSON response with validation results for all files
    """
    try:
        data = request.get_json()
        
        if not data or 'files' not in data:
            return jsonify({
                'valid': False,
                'message': 'Invalid request: missing "files" parameter',
                'errors': []
            }), 400
        
        files = data.get('files', [])
        xml_dir = data.get('xml_dir', './xml_files')
        
        results = []
        all_valid = True
        
        for file_info in files:
            xml_filename = file_info.get('xml_filename')
            schema_path = file_info.get('schema_path')
            
            if not xml_filename:
                results.append({
                    'xml_filename': 'unknown',
                    'valid': False,
                    'message': 'Missing xml_filename'
                })
                all_valid = False
                continue
            
            xml_file_path = os.path.join(xml_dir, xml_filename)
            result = validate_xml_against_schema(xml_file_path, schema_path)
            result['xml_filename'] = xml_filename
            results.append(result)
            
            if not result['valid']:
                all_valid = False
        
        status_code = 200 if all_valid else 400
        
        return jsonify({
            'all_valid': all_valid,
            'results': results
        }), status_code
    
    except Exception as e:
        return jsonify({
            'all_valid': False,
            'message': 'Server error',
            'results': [],
            'errors': [str(e)]
        }), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)

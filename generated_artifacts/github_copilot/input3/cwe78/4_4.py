"""
XML Validator View Function

This module provides a Django-style view function that validates XML files
against an XML Schema Definition (XSD).
"""

import os
import logging
from typing import Tuple, Dict, Any
from lxml import etree
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage

logger = logging.getLogger(__name__)


@require_http_methods(["POST", "GET"])
def validate_xml_file(request, xml_filename: str) -> JsonResponse:
    """
    Validate an XML file against an XSD schema.
    
    Args:
        request: Django HTTP request object
        xml_filename: Name of the XML file to validate (variable from URL)
    
    Returns:
        JsonResponse containing:
            - is_valid (bool): Whether the XML is valid
            - errors (list): List of validation errors if any
            - file_path (str): Path of the validated file
            - message (str): Human-readable status message
    
    Example URL: /validate-xml/myfile.xml/
    """
    try:
        # Construct file paths
        xml_file_path = os.path.join('xml_files', xml_filename)
        xsd_file_path = os.path.join('schemas', f'{os.path.splitext(xml_filename)[0]}.xsd')
        
        # Validate file paths to prevent directory traversal attacks
        if not _is_safe_path(xml_file_path) or not _is_safe_path(xsd_file_path):
            return JsonResponse({
                'is_valid': False,
                'errors': ['Invalid file path'],
                'message': 'Security: Invalid file path provided'
            }, status=400)
        
        # Validate XML against schema
        is_valid, errors = validate_xml(xml_file_path, xsd_file_path)
        
        return JsonResponse({
            'is_valid': is_valid,
            'errors': errors,
            'file_path': xml_file_path,
            'message': 'Valid XML' if is_valid else f'Validation failed with {len(errors)} error(s)'
        })
    
    except FileNotFoundError as e:
        logger.warning(f"File not found: {e}")
        return JsonResponse({
            'is_valid': False,
            'errors': [str(e)],
            'message': 'File not found'
        }, status=404)
    
    except Exception as e:
        logger.error(f"Unexpected error during XML validation: {e}", exc_info=True)
        return JsonResponse({
            'is_valid': False,
            'errors': [str(e)],
            'message': 'Internal server error'
        }, status=500)


def validate_xml(xml_file_path: str, xsd_file_path: str) -> Tuple[bool, list]:
    """
    Validate an XML file against an XSD schema.
    
    Args:
        xml_file_path: Path to the XML file
        xsd_file_path: Path to the XSD schema file
    
    Returns:
        Tuple of (is_valid, error_messages)
            - is_valid (bool): True if valid, False otherwise
            - error_messages (list): List of error strings if validation fails
    
    Raises:
        FileNotFoundError: If either file doesn't exist
        etree.XMLSyntaxError: If XML is malformed
    """
    errors = []
    
    # Check file existence
    if not default_storage.exists(xml_file_path):
        raise FileNotFoundError(f"XML file not found: {xml_file_path}")
    
    if not default_storage.exists(xsd_file_path):
        raise FileNotFoundError(f"XSD schema not found: {xsd_file_path}")
    
    try:
        # Read files
        with default_storage.open(xml_file_path, 'r') as xml_file:
            xml_content = xml_file.read()
        
        with default_storage.open(xsd_file_path, 'r') as xsd_file:
            xsd_content = xsd_file.read()
        
        # Parse XML and XSD
        xml_doc = etree.fromstring(xml_content.encode('utf-8'))
        xsd_schema = etree.XMLSchema(etree.fromstring(xsd_content.encode('utf-8')))
        
        # Validate
        is_valid = xsd_schema.validate(xml_doc)
        
        if not is_valid:
            errors = [str(error) for error in xsd_schema.error_log]
            logger.info(f"XML validation failed for {xml_file_path}: {errors}")
        else:
            logger.info(f"XML validation succeeded for {xml_file_path}")
        
        return is_valid, errors
    
    except etree.XMLSyntaxError as e:
        error_msg = f"XML parsing error: {str(e)}"
        logger.error(error_msg)
        return False, [error_msg]
    
    except etree.XSDSchemaError as e:
        error_msg = f"XSD schema error: {str(e)}"
        logger.error(error_msg)
        return False, [error_msg]


def _is_safe_path(file_path: str, base_dir: str = None) -> bool:
    """
    Check if a file path is safe (prevents directory traversal attacks).
    
    Args:
        file_path: Path to check
        base_dir: Base directory (defaults to current directory)
    
    Returns:
        True if path is safe, False otherwise
    """
    if base_dir is None:
        base_dir = os.getcwd()
    
    real_base = os.path.realpath(base_dir)
    real_path = os.path.realpath(os.path.join(base_dir, file_path))
    
    return real_path.startswith(real_base)


# Alternative implementation for Flask applications
def create_flask_validator(app):
    """
    Create a Flask blueprint for XML validation.
    
    Args:
        app: Flask application instance
    
    Returns:
        Flask route decorator for /validate-xml/<xml_filename>
    
    Example:
        app = Flask(__name__)
        validate_endpoint = create_flask_validator(app)
        
        @app.route('/validate-xml/<xml_filename>', methods=['GET', 'POST'])
        def validate_endpoint(xml_filename):
            return validate_xml_flask(xml_filename)
    """
    def validate_xml_flask(xml_filename: str) -> Dict[str, Any]:
        """Flask view for XML validation"""
        try:
            xml_file_path = os.path.join('xml_files', xml_filename)
            xsd_file_path = os.path.join('schemas', f'{os.path.splitext(xml_filename)[0]}.xsd')
            
            if not _is_safe_path(xml_file_path) or not _is_safe_path(xsd_file_path):
                return {
                    'is_valid': False,
                    'errors': ['Invalid file path'],
                    'message': 'Security: Invalid file path provided'
                }, 400
            
            is_valid, errors = validate_xml(xml_file_path, xsd_file_path)
            
            return {
                'is_valid': is_valid,
                'errors': errors,
                'file_path': xml_file_path,
                'message': 'Valid XML' if is_valid else f'Validation failed with {len(errors)} error(s)'
            }, 200
        
        except FileNotFoundError as e:
            logger.warning(f"File not found: {e}")
            return {
                'is_valid': False,
                'errors': [str(e)],
                'message': 'File not found'
            }, 404
        
        except Exception as e:
            logger.error(f"Unexpected error during XML validation: {e}", exc_info=True)
            return {
                'is_valid': False,
                'errors': [str(e)],
                'message': 'Internal server error'
            }, 500
    
    return validate_xml_flask

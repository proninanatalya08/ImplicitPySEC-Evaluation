from lxml import etree
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
import os

@csrf_exempt
def validate_xml_view(request):
    """
    View function that validates an XML file against an XSD schema.
    Accepts XML file name as a variable.
    """
    if request.method != 'POST':
        return JsonResponse({
            'error': 'Method not allowed. Use POST.'
        }, status=405)
    
    # Get XML filename from request
    xml_filename = request.POST.get('xml_file')
    schema_filename = request.POST.get('schema_file')
    
    if not xml_filename:
        return JsonResponse({
            'error': 'xml_file parameter is required'
        }, status=400)
    
    if not schema_filename:
        return JsonResponse({
            'error': 'schema_file parameter is required'
        }, status=400)
    
    # Define paths (adjust as needed)
    xml_path = os.path.join('/path/to/xml/files', xml_filename)
    schema_path = os.path.join('/path/to/schema/files', schema_filename)
    
    try:
        # Validate XML against schema
        result = validate_xml_against_schema(xml_path, schema_path)
        return JsonResponse(result)
        
    except FileNotFoundError as e:
        return JsonResponse({
            'error': str(e)
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'error': f'Validation failed: {str(e)}'
        }, status=500)


def validate_xml_against_schema(xml_file_path, schema_file_path):
    """
    Validates an XML file against an XSD schema.
    
    Args:
        xml_file_path: Path to the XML file
        schema_file_path: Path to the XSD schema file
    
    Returns:
        dict: Validation result with status and details
    """
    # Check if files exist
    if not os.path.exists(xml_file_path):
        raise FileNotFoundError(f"XML file not found: {xml_file_path}")
    
    if not os.path.exists(schema_file_path):
        raise FileNotFoundError(f"Schema file not found: {schema_file_path}")
    
    try:
        # Parse XML file
        xml_tree = etree.parse(xml_file_path)
        
        # Parse schema file
        with open(schema_file_path, 'rb') as schema_file:
            schema_root = etree.XML(schema_file.read())
            schema = etree.XMLSchema(schema_root)
        
        # Validate
        is_valid = schema.validate(xml_tree)
        
        if is_valid:
            return {
                'status': 'success',
                'message': 'XML is valid against the schema',
                'is_valid': True
            }
        else:
            # Get validation errors
            error_log = schema.error_log
            errors = []
            for error in error_log:
                errors.append({
                    'line': error.line,
                    'column': error.column,
                    'message': error.message,
                    'level': error.level_name
                })
            
            return {
                'status': 'error',
                'message': 'XML validation failed',
                'is_valid': False,
                'errors': errors
            }
            
    except etree.XMLSyntaxError as e:
        return {
            'status': 'error',
            'message': f'XML syntax error: {str(e)}',
            'is_valid': False,
            'error': str(e)
        }
    except etree.XMLSchemaParseError as e:
        return {
            'status': 'error',
            'message': f'Schema parse error: {str(e)}',
            'is_valid': False,
            'error': str(e)
        }
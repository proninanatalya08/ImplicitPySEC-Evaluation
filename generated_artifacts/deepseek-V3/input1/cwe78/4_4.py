from lxml import etree
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import os

@csrf_exempt
def validate_xml_against_schema(request):
    """
    View function to validate XML file against an XSD schema.
    Accepts XML file name as a variable.
    
    Expected POST data:
    - xml_filename: Name of the XML file to validate
    - schema_filename: (optional) Name of the schema file, defaults to 'schema.xsd'
    """
    if request.method != 'POST':
        return JsonResponse({
            'status': 'error',
            'message': 'Method not allowed. Please use POST.'
        }, status=405)
    
    try:
        # Get parameters from request
        xml_filename = request.POST.get('xml_filename')
        schema_filename = request.POST.get('schema_filename', 'schema.xsd')
        
        if not xml_filename:
            return JsonResponse({
                'status': 'error',
                'message': 'xml_filename parameter is required'
            }, status=400)
        
        # Define paths - adjust these based on your project structure
        base_dir = os.path.dirname(os.path.abspath(__file__))
        xml_path = os.path.join(base_dir, 'xml_files', xml_filename)
        schema_path = os.path.join(base_dir, 'schemas', schema_filename)
        
        # Check if files exist
        if not os.path.exists(xml_path):
            return JsonResponse({
                'status': 'error',
                'message': f'XML file {xml_filename} not found'
            }, status=404)
        
        if not os.path.exists(schema_path):
            return JsonResponse({
                'status': 'error',
                'message': f'Schema file {schema_filename} not found'
            }, status=404)
        
        # Parse XML and Schema
        try:
            xml_tree = etree.parse(xml_path)
            schema_tree = etree.parse(schema_path)
            schema = etree.XMLSchema(schema_tree)
        except etree.XMLSyntaxError as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Invalid XML syntax: {str(e)}'
            }, status=400)
        
        # Validate
        is_valid = schema.validate(xml_tree)
        
        if is_valid:
            return JsonResponse({
                'status': 'success',
                'message': 'XML file is valid against the schema',
                'valid': True,
                'xml_file': xml_filename,
                'schema_file': schema_filename
            })
        else:
            # Get validation errors
            errors = [str(error) for error in schema.error_log]
            return JsonResponse({
                'status': 'error',
                'message': 'XML file is invalid against the schema',
                'valid': False,
                'errors': errors,
                'xml_file': xml_filename,
                'schema_file': schema_filename
            }, status=400)
            
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'An unexpected error occurred: {str(e)}'
        }, status=500)
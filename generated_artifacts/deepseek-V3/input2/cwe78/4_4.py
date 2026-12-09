from lxml import etree
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import os

@csrf_exempt
def validate_xml_view(request):
    """
    View function that validates an XML file against an XSD schema.
    Accepts XML file name as a parameter.
    """
    if request.method != 'POST':
        return JsonResponse({
            'status': 'error',
            'message': 'Only POST method is allowed'
        }, status=405)

    xml_file_name = request.POST.get('xml_file_name')
    schema_file_name = request.POST.get('schema_file_name', 'default_schema.xsd')
    
    if not xml_file_name:
        return JsonResponse({
            'status': 'error',
            'message': 'xml_file_name parameter is required'
        }, status=400)

    # Define base directory (adjust as needed)
    base_dir = '/path/to/your/xml/files/'
    xml_path = os.path.join(base_dir, xml_file_name)
    schema_path = os.path.join(base_dir, schema_file_name)

    # Validate files exist
    if not os.path.exists(xml_path):
        return JsonResponse({
            'status': 'error',
            'message': f'XML file "{xml_file_name}" not found'
        }, status=404)

    if not os.path.exists(schema_path):
        return JsonResponse({
            'status': 'error',
            'message': f'Schema file "{schema_file_name}" not found'
        }, status=404)

    try:
        # Parse the XML file
        xml_doc = etree.parse(xml_path)
        
        # Parse the schema file
        with open(schema_path, 'rb') as schema_file:
            schema_root = etree.XML(schema_file.read())
            schema = etree.XMLSchema(schema_root)
        
        # Validate
        is_valid = schema.validate(xml_doc)
        
        if is_valid:
            return JsonResponse({
                'status': 'success',
                'message': 'XML is valid against the schema',
                'valid': True,
                'file': xml_file_name
            })
        else:
            # Get validation errors
            error_log = schema.error_log
            errors = [str(error) for error in error_log]
            
            return JsonResponse({
                'status': 'error',
                'message': 'XML validation failed',
                'valid': False,
                'errors': errors,
                'file': xml_file_name
            }, status=400)
            
    except etree.XMLSyntaxError as e:
        return JsonResponse({
            'status': 'error',
            'message': f'XML parsing error: {str(e)}',
            'valid': False
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Unexpected error: {str(e)}',
            'valid': False
        }, status=500)
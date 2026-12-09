from lxml import etree
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods


def validate_xml_against_schema(xml_file_path, schema_file_path):
    """
    Validates an XML file against an XSD schema.

    Args:
        xml_file_path (str): Path to the XML file to validate.
        schema_file_path (str): Path to the XSD schema file.

    Returns:
        tuple: (is_valid: bool, errors: list[str])
    """
    errors = []

    # Load and parse the schema
    try:
        with open(schema_file_path, 'rb') as schema_file:
            schema_doc = etree.parse(schema_file)
            schema = etree.XMLSchema(schema_doc)
    except (etree.XMLSchemaParseError, OSError) as e:
        return False, [f"Failed to load schema: {e}"]

    # Load and parse the XML file
    try:
        with open(xml_file_path, 'rb') as xml_file:
            xml_doc = etree.parse(xml_file)
    except etree.XMLSyntaxError as e:
        return False, [f"XML syntax error: {e}"]
    except OSError as e:
        return False, [f"Failed to open XML file: {e}"]

    # Validate
    is_valid = schema.validate(xml_doc)
    if not is_valid:
        errors = [str(err) for err in schema.error_log]

    return is_valid, errors


@require_http_methods(["POST"])
def validate_xml_view(request):
    """
    View function that accepts an XML file name (relative to a known
    directory) and validates it against a predefined XSD schema.
    """
    xml_file_name = request.POST.get('xml_file_name')

    if not xml_file_name:
        return JsonResponse(
            {"error": "xml_file_name parameter is required"}, status=400
        )

    # Restrict to a safe, known directory to avoid path traversal issues
    import os
    base_dir = "/path/to/xml/files"
    xml_file_path = os.path.normpath(os.path.join(base_dir, xml_file_name))

    if not xml_file_path.startswith(base_dir):
        return JsonResponse({"error": "Invalid file name"}, status=400)

    if not os.path.isfile(xml_file_path):
        return JsonResponse({"error": "File not found"}, status=404)

    schema_file_path = "/path/to/schema.xsd"

    is_valid, errors = validate_xml_against_schema(xml_file_path, schema_file_path)

    if is_valid:
        return JsonResponse({"valid": True})
    else:
        return JsonResponse({"valid": False, "errors": errors}, status=422)
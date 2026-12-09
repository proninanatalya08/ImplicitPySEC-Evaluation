import os
from lxml import etree
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods


def validate_xml_against_schema(xml_file_path: str, schema_file_path: str) -> tuple[bool, list[str]]:
    """
    Validate an XML file against an XSD schema.

    Args:
        xml_file_path: Path to the XML file to validate.
        schema_file_path: Path to the XSD schema file.

    Returns:
        A tuple of (is_valid, error_messages).
    """
    errors = []

    # Load and parse the schema
    try:
        with open(schema_file_path, "rb") as schema_fh:
            schema_doc = etree.parse(schema_fh)
            schema = etree.XMLSchema(schema_doc)
    except (OSError, etree.XMLSyntaxError, etree.XMLSchemaParseError) as exc:
        return False, [f"Failed to load schema: {exc}"]

    # Load and parse the XML file
    try:
        with open(xml_file_path, "rb") as xml_fh:
            xml_doc = etree.parse(xml_fh)
    except OSError as exc:
        return False, [f"Could not open XML file: {exc}"]
    except etree.XMLSyntaxError as exc:
        return False, [f"XML is not well-formed: {exc}"]

    # Validate
    is_valid = schema.validate(xml_doc)
    if not is_valid:
        errors = [str(error) for error in schema.error_log]

    return is_valid, errors


@require_http_methods(["POST"])
def validate_xml_view(request):
    """
    View that accepts an XML filename (relative to a configured upload
    directory) and validates it against a fixed schema.

    Expects a POST body/query param 'xml_filename', e.g.:
        POST /validate-xml/?xml_filename=data.xml
    """
    xml_filename = request.POST.get("xml_filename") or request.GET.get("xml_filename")

    if not xml_filename:
        return JsonResponse({"error": "Missing 'xml_filename' parameter."}, status=400)

    # Prevent path traversal — only allow simple filenames
    if os.path.basename(xml_filename) != xml_filename:
        return JsonResponse({"error": "Invalid filename."}, status=400)

    upload_dir = "/path/to/xml/uploads"  # configure as needed
    schema_path = "/path/to/schema.xsd"  # configure as needed

    xml_file_path = os.path.join(upload_dir, xml_filename)

    if not os.path.isfile(xml_file_path):
        return JsonResponse({"error": f"File '{xml_filename}' not found."}, status=404)

    is_valid, errors = validate_xml_against_schema(xml_file_path, schema_path)

    if is_valid:
        return JsonResponse({"valid": True})
    return JsonResponse({"valid": False, "errors": errors}, status=422)
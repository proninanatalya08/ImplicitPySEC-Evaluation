from lxml import etree
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import os


def validate_xml_against_schema(xml_file_path, xsd_file_path):
    """
    Validates an XML file against an XSD schema.

    Args:
        xml_file_path (str): Path to the XML file to validate.
        xsd_file_path (str): Path to the XSD schema file.

    Returns:
        tuple: (is_valid (bool), errors (list of str))
    """
    if not os.path.isfile(xml_file_path):
        return False, [f"XML file not found: {xml_file_path}"]

    if not os.path.isfile(xsd_file_path):
        return False, [f"Schema file not found: {xsd_file_path}"]

    try:
        with open(xsd_file_path, "rb") as schema_file:
            schema_doc = etree.parse(schema_file)
            schema = etree.XMLSchema(schema_doc)
    except etree.XMLSchemaParseError as e:
        return False, [f"Invalid schema file: {e}"]

    try:
        with open(xml_file_path, "rb") as xml_file:
            xml_doc = etree.parse(xml_file)
    except etree.XMLSyntaxError as e:
        return False, [f"XML is not well-formed: {e}"]

    is_valid = schema.validate(xml_doc)

    if is_valid:
        return True, []

    errors = [
        f"Line {error.line}: {error.message}"
        for error in schema.error_log
    ]
    return False, errors


@require_http_methods(["GET", "POST"])
def validate_xml_view(request):
    """
    Django view that validates a named XML file against a fixed (or
    request-supplied) schema, returning a JSON result.

    Example usage:
        GET /validate-xml/?filename=upload.xml
    """
    xml_filename = request.GET.get("filename") or request.POST.get("filename")

    if not xml_filename:
        return JsonResponse(
            {"error": "Missing 'filename' parameter."}, status=400
        )

    # Restrict to a known directory to avoid path traversal
    upload_dir = "/path/to/uploaded/xmls"
    schema_path = "/path/to/schema.xsd"

    xml_path = os.path.join(upload_dir, os.path.basename(xml_filename))

    is_valid, errors = validate_xml_against_schema(xml_path, schema_path)

    return JsonResponse(
        {
            "filename": xml_filename,
            "valid": is_valid,
            "errors": errors,
        },
        status=200 if is_valid else 422,
    )
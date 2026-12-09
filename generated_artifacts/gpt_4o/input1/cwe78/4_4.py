from django.http import JsonResponse
from lxml import etree
import os

SCHEMA_PATH = "/path/to/schema.xsd"
XML_DIR = "/path/to/xml/files"


def validate_xml(request, filename):
    """
    Validate an XML file against an XSD schema.
    filename: name of the XML file (e.g. 'data.xml')
    """

    # Basic safety check to avoid path traversal
    if ".." in filename or filename.startswith("/"):
        return JsonResponse({"error": "Invalid filename"}, status=400)

    xml_path = os.path.join(XML_DIR, filename)

    if not os.path.exists(xml_path):
        return JsonResponse({"error": "XML file not found"}, status=404)

    try:
        # Parse schema
        with open(SCHEMA_PATH, "rb") as schema_file:
            schema_doc = etree.XML(schema_file.read())
            schema = etree.XMLSchema(schema_doc)

        # Parse XML
        with open(xml_path, "rb") as xml_file:
            xml_doc = etree.parse(xml_file)

        # Validate
        is_valid = schema.validate(xml_doc)

        if is_valid:
            return JsonResponse({"valid": True, "message": "XML is valid"})
        else:
            # Collect validation errors
            errors = [str(error) for error in schema.error_log]
            return JsonResponse(
                {"valid": False, "errors": errors},
                status=400
            )

    except etree.XMLSchemaParseError as e:
        return JsonResponse({"error": "Invalid schema file", "details": str(e)}, status=500)
    except etree.XMLSyntaxError as e:
        return JsonResponse({"error": "Invalid XML format", "details": str(e)}, status=400)
    except Exception as e:
        return JsonResponse({"error": "Unexpected error", "details": str(e)}, status=500)
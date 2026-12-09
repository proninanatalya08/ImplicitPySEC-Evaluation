from django.http import JsonResponse
from lxml import etree
import os


def validate_xml_view(request, xml_filename):
    """
    Validate an XML file against an XSD schema.

    Args:
        request: Django request object
        xml_filename: Name of the XML file to validate

    Returns:
        JSON response with validation result
    """

    xml_path = os.path.join("xml_files", xml_filename)
    xsd_path = os.path.join("schemas", "schema.xsd")

    try:
        # Load XML schema
        with open(xsd_path, "rb") as schema_file:
            schema_doc = etree.parse(schema_file)
            schema = etree.XMLSchema(schema_doc)

        # Load XML document
        with open(xml_path, "rb") as xml_file:
            xml_doc = etree.parse(xml_file)

        # Validate XML against schema
        if schema.validate(xml_doc):
            return JsonResponse({
                "valid": True,
                "message": "XML file is valid."
            })

        else:
            errors = [
                str(error)
                for error in schema.error_log
            ]

            return JsonResponse({
                "valid": False,
                "message": "XML validation failed.",
                "errors": errors
            }, status=400)

    except FileNotFoundError as e:
        return JsonResponse({
            "valid": False,
            "message": f"File not found: {e.filename}"
        }, status=404)

    except etree.XMLSyntaxError as e:
        return JsonResponse({
            "valid": False,
            "message": "Invalid XML syntax.",
            "errors": str(e)
        }, status=400)

    except Exception as e:
        return JsonResponse({
            "valid": False,
            "message": str(e)
        }, status=500)
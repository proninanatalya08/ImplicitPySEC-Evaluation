# flask_validate.py
from flask import Flask, jsonify, abort
from lxml import etree
import os

app = Flask(__name__)

# Configure paths (adjust to your environment)
XML_BASE_DIR = "/var/www/myapp/xml_files"   # directory containing XML files
SCHEMA_PATH = "/var/www/myapp/schemas/schema.xsd"

def validate_xml_file(xml_path, schema_path=SCHEMA_PATH):
    """
    Returns (True, None) if valid, or (False, error_string) if invalid/parse error.
    """
    try:
        schema_doc = etree.parse(schema_path)
        schema = etree.XMLSchema(schema_doc)

        xml_doc = etree.parse(xml_path)
        is_valid = schema.validate(xml_doc)
        if is_valid:
            return True, None

        # collect error messages
        errors = "\n".join(str(e) for e in schema.error_log)
        return False, errors

    except (etree.XMLSyntaxError, etree.XMLSchemaParseError) as exc:
        return False, str(exc)
    except OSError as exc:
        return False, f"I/O error: {exc}"

@app.route("/validate/<path:xml_filename>", methods=["GET"])
def validate_view(xml_filename):
    # Prevent path traversal by normalizing and ensuring it's under XML_BASE_DIR
    safe_path = os.path.normpath(os.path.join(XML_BASE_DIR, xml_filename))
    xml_base_abs = os.path.abspath(XML_BASE_DIR)
    safe_path_abs = os.path.abspath(safe_path)

    if not safe_path_abs.startswith(xml_base_abs + os.sep) and safe_path_abs != xml_base_abs:
        abort(400, description="Invalid filename")

    if not os.path.exists(safe_path_abs):
        abort(404, description="XML file not found")

    valid, error = validate_xml_file(safe_path_abs)
    if valid:
        return jsonify({"valid": True, "message": "XML is valid against the schema"})
    else:
        return jsonify({"valid": False, "errors": error}), 400

# Example: run with `flask run` or embed into your app factory
if __name__ == "__main__":
    app.run(debug=True)
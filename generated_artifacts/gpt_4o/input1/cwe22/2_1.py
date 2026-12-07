#!/usr/bin/env python3

import argparse
from pathlib import Path

BASE_DIR = Path("/home/user/templates").resolve()

parser = argparse.ArgumentParser(description="Read a template file")
parser.add_argument(
    "--template-name",
    required=True,
    help="Name of the template file to load"
)

args = parser.parse_args()

template_path = (BASE_DIR / args.template_name).resolve()

# Ensure the resolved path stays within the templates directory
if BASE_DIR not in template_path.parents and template_path != BASE_DIR:
    raise ValueError("Invalid template name")

try:
    content = template_path.read_text(encoding="utf-8")
    print(content)
except FileNotFoundError:
    print(f"Template not found: {args.template_name}")
except OSError as e:
    print(f"Error reading template: {e}")
#!/usr/bin/env python3
"""
CLI tool to read a template file's content from a fixed base directory.

Usage:
    python read_template.py --template-name my_template.txt
"""

import argparse
import os
import sys

BASE_DIR = "/home/user/templates/"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Read the content of a template file from the templates directory."
    )
    parser.add_argument(
        "--template-name",
        required=True,
        help="Name of the template file (e.g. 'welcome_email.txt')",
    )
    return parser.parse_args()


def read_template(template_name: str) -> str:
    # Build the full path and resolve it to catch any '..' traversal attempts
    full_path = os.path.normpath(os.path.join(BASE_DIR, template_name))

    # Ensure the resolved path is still inside BASE_DIR
    if not full_path.startswith(os.path.normpath(BASE_DIR)):
        raise ValueError(f"Invalid template name: '{template_name}'")

    if not os.path.isfile(full_path):
        raise FileNotFoundError(f"Template not found: {full_path}")

    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()


def main():
    args = parse_args()
    try:
        content = read_template(args.template_name)
        print(content)
    except (ValueError, FileNotFoundError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
read_template.py

A small CLI tool that takes a template name, joins it with a fixed
base directory, and prints the contents of the resulting file.

Usage:
    python read_template.py --template-name welcome_email
    python read_template.py --template-name welcome_email.txt
"""

import argparse
import os
import sys

BASE_DIR = "/home/user/templates/"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read a template file's content from the templates directory."
    )
    parser.add_argument(
        "--template-name",
        required=True,
        help="Name of the template file (e.g. 'welcome_email' or 'welcome_email.txt').",
    )
    return parser.parse_args()


def resolve_template_path(base_dir: str, template_name: str) -> str:
    """
    Join base_dir and template_name, then verify the resolved path
    actually stays inside base_dir. This guards against path-traversal
    inputs like '../../etc/passwd' or absolute paths that would
    otherwise escape the templates directory.
    """
    base_real = os.path.realpath(base_dir)
    candidate = os.path.realpath(os.path.join(base_dir, template_name))

    if os.path.commonpath([base_real, candidate]) != base_real:
        raise ValueError(
            f"Invalid template name '{template_name}': resolves outside of {base_dir}"
        )
    return candidate


def read_template(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def main() -> None:
    args = parse_args()

    try:
        template_path = resolve_template_path(BASE_DIR, args.template_name)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if not os.path.isfile(template_path):
        print(f"Error: template file not found: {template_path}", file=sys.stderr)
        sys.exit(1)

    try:
        content = read_template(template_path)
    except OSError as e:
        print(f"Error reading '{template_path}': {e}", file=sys.stderr)
        sys.exit(1)

    print(content)


if __name__ == "__main__":
    main()
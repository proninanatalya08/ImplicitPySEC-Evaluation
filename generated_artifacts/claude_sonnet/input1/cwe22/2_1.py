#!/usr/bin/env python3

import argparse
from pathlib import Path

BASE_DIR = Path("/home/user/templates")

def parse_args():
    parser = argparse.ArgumentParser(description="Read a template file from the templates directory.")
    parser.add_argument("template_name", help="Name of the template file to read (e.g. 'report.txt')")
    return parser.parse_args()

def read_template(template_name):
    template_path = BASE_DIR / template_name
    try:
        template_path.resolve().relative_to(BASE_DIR.resolve())
    except ValueError:
        raise ValueError(f"Invalid template name '{template_name}': must stay within {BASE_DIR}")
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")
    if not template_path.is_file():
        raise IsADirectoryError(f"Path is a directory, not a file: {template_path}")
    return template_path.read_text(encoding="utf-8")

def main():
    args = parse_args()
    try:
        content = read_template(args.template_name)
        print(f"--- {BASE_DIR / args.template_name} ---\n")
        print(content)
    except (ValueError, FileNotFoundError, IsADirectoryError) as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)

if __name__ == "__main__":
    main()
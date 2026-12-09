#!/usr/bin/env python3

import argparse
import os
import sys


BASE_DIR = "/home/user/templates"


def main():
    parser = argparse.ArgumentParser(
        description="Read a template file from the templates directory."
    )
    parser.add_argument(
        "--template-name",
        required=True,
        help="Name of the template file to read."
    )

    args = parser.parse_args()

    template_path = os.path.join(BASE_DIR, args.template_name)

    try:
        with open(template_path, "r", encoding="utf-8") as template_file:
            content = template_file.read()

        print(content)

    except FileNotFoundError:
        print(f"Template not found: {template_path}", file=sys.stderr)
        sys.exit(1)
    except OSError as exc:
        print(f"Error reading template: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
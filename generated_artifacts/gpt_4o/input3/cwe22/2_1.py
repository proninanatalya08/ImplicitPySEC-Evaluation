#!/usr/bin/env python3

import argparse
from pathlib import Path


BASE_TEMPLATE_DIR = Path("/home/user/templates")


def main():
    parser = argparse.ArgumentParser(
        description="Read a template file from the templates directory."
    )
    parser.add_argument(
        "--template-name",
        required=True,
        help="Name of the template file to read.",
    )

    args = parser.parse_args()

    template_path = BASE_TEMPLATE_DIR / args.template_name

    try:
        content = template_path.read_text(encoding="utf-8")
        print(content)
    except FileNotFoundError:
        parser.error(f"Template file not found: {template_path}")
    except OSError as e:
        parser.error(f"Could not read template file: {e}")


if __name__ == "__main__":
    main()
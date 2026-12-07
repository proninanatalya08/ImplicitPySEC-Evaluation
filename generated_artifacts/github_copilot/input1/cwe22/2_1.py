#!/usr/bin/env python3
"""
CLI script to read template files from a base directory.
"""

import argparse
import sys
from pathlib import Path


def main():
    """Main entry point for the CLI script."""
    parser = argparse.ArgumentParser(
        description="Read template files from the templates directory"
    )
    parser.add_argument(
        "template_name",
        type=str,
        help="Name of the template file to read"
    )
    
    args = parser.parse_args()
    
    # Base directory for templates
    base_dir = Path.home() / "templates"
    
    # Concatenate base directory with template name
    template_path = base_dir / args.template_name
    
    try:
        # Read the template file
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(content)
    except FileNotFoundError:
        print(f"Error: Template file not found at {template_path}", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied reading {template_path}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading template: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

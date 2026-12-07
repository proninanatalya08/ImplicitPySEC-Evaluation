#!/usr/bin/env python3
"""
CLI script to read template files from a templates directory.
"""

import argparse
import os
import sys


def main():
    # Create argument parser
    parser = argparse.ArgumentParser(
        description="Read and display content of template files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s my-template
  %(prog)s --template my-template
  %(prog)s my-template.txt
        """
    )
    
    # Add template-name argument
    parser.add_argument(
        "template_name",
        help="Name of the template file to read (without path)"
    )
    
    # Optional argument for base directory (with default)
    parser.add_argument(
        "--base-dir",
        default="/home/user/templates/",
        help="Base directory for templates (default: /home/user/templates/)"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Construct full file path
    template_path = os.path.join(args.base_dir, args.template_name)
    
    # Read and display template content
    try:
        with open(template_path, 'r', encoding='utf-8') as file:
            content = file.read()
            print(content)
    except FileNotFoundError:
        print(f"Error: Template file not found: {template_path}", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied reading file: {template_path}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading template: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

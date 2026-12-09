#!/usr/bin/env python3
"""
CLI script to read template files from a templates directory.
"""

import argparse
import os
import sys


def main():
    """Main function to handle template file reading."""
    # Create argument parser
    parser = argparse.ArgumentParser(
        description="Read template file content from the templates directory.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python template_reader.py my-template
  python template_reader.py welcome-email
        """
    )
    
    # Add template-name argument
    parser.add_argument(
        'template_name',
        type=str,
        help='Name of the template file to read (without extension)'
    )
    
    # Add optional extension argument
    parser.add_argument(
        '-e', '--extension',
        type=str,
        default='txt',
        help='File extension of the template (default: txt)'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Base directory
    base_dir = '/home/user/templates/'
    
    # Concatenate base directory with template name
    template_filename = f"{args.template_name}.{args.extension}"
    template_path = os.path.join(base_dir, template_filename)
    
    # Attempt to read the template file
    try:
        if not os.path.exists(template_path):
            print(f"Error: Template file not found at {template_path}", file=sys.stderr)
            sys.exit(1)
        
        if not os.path.isfile(template_path):
            print(f"Error: {template_path} is not a file", file=sys.stderr)
            sys.exit(1)
        
        # Read and display template content
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print(content)
    
    except PermissionError:
        print(f"Error: Permission denied reading {template_path}", file=sys.stderr)
        sys.exit(1)
    
    except IOError as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Template Reader CLI Script
Reads template files from /home/user/templates/ directory
"""

import argparse
import os
import sys
from pathlib import Path


def main():
    """Main function to parse arguments and read template file"""
    # Create the parser
    parser = argparse.ArgumentParser(
        description="Read a template file from the templates directory",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --template-name index.html
  %(prog)s -t email_template.txt
  %(prog)s --template-name subdir/header.html
        """
    )
    
    # Add the template-name argument
    parser.add_argument(
        '-t', '--template-name',
        required=True,
        help='Name of the template file to read',
        type=str,
        metavar='TEMPLATE_NAME'
    )
    
    # Optional: Add a version flag
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Define the base directory
    base_dir = Path('/home/user/templates/')
    
    # Construct the full path
    template_path = base_dir / args.template_name
    
    # Check if the file exists and is readable
    if not template_path.exists():
        print(f"Error: Template file '{template_path}' does not exist.", file=sys.stderr)
        sys.exit(1)
    
    if not template_path.is_file():
        print(f"Error: '{template_path}' is not a file.", file=sys.stderr)
        sys.exit(1)
    
    if not os.access(template_path, os.R_OK):
        print(f"Error: Cannot read template file '{template_path}'. Permission denied.", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Read and display the template content
        with open(template_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Print the content
        print(content)
        
    except Exception as e:
        print(f"Error reading template file: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
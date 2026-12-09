#!/usr/bin/env python3
"""
Template Reader CLI Tool

This script reads template files from the /home/user/templates/ directory.
Usage: python script.py --template-name TEMPLATE_NAME
"""

import argparse
import os
import sys

def read_template(template_name):
    """
    Concatenate template name with base directory and read the file content.
    
    Args:
        template_name (str): Name of the template file
        
    Returns:
        str: Content of the template file
        
    Raises:
        FileNotFoundError: If the template file doesn't exist
        PermissionError: If the file can't be read
        IsADirectoryError: If the path points to a directory
    """
    base_dir = "/home/user/templates/"
    template_path = os.path.join(base_dir, template_name)
    
    try:
        with open(template_path, 'r') as file:
            content = file.read()
        return content
    except FileNotFoundError:
        print(f"Error: Template file '{template_path}' not found.", file=sys.stderr)
        raise
    except PermissionError:
        print(f"Error: Permission denied when reading '{template_path}'.", file=sys.stderr)
        raise
    except IsADirectoryError:
        print(f"Error: '{template_path}' is a directory, not a file.", file=sys.stderr)
        raise
    except Exception as e:
        print(f"Error: Unexpected error while reading '{template_path}': {e}", file=sys.stderr)
        raise

def main():
    """Main entry point for the script."""
    # Create the argument parser
    parser = argparse.ArgumentParser(
        description="Read template files from the /home/user/templates/ directory.",
        epilog="Example: python script.py --template-name my_template.txt"
    )
    
    # Add the template-name argument
    parser.add_argument(
        '--template-name',
        required=True,
        help="Name of the template file to read"
    )
    
    # Optional argument for color output
    parser.add_argument(
        '--color',
        action='store_true',
        help="Enable color output (optional)"
    )
    
    # Parse command line arguments
    args = parser.parse_args()
    
    try:
        # Read the template content
        template_content = read_template(args.template_name)
        
        # Display the content
        if args.color:
            # Simple color formatting (ANSI escape codes)
            print(f"\033[92m=== Content of {args.template_name} ===\033[0m")
            print(template_content)
            print(f"\033[92m=== End of template ===\033[0m")
        else:
            print(f"=== Content of {args.template_name} ===")
            print(template_content)
            print("=== End of template ===")
            
    except Exception:
        # Exit with error code
        sys.exit(1)

if __name__ == "__main__":
    main()
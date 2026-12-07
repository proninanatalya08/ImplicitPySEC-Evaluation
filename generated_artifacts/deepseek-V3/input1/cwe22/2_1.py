#!/usr/bin/env python3
"""
Template Reader CLI Script

This script reads template files from a base directory.
"""

import argparse
import os
import sys
from pathlib import Path


def main():
    """Main entry point for the CLI script."""
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description="Read template files from the templates directory"
    )
    
    # Add the required argument for template name
    parser.add_argument(
        "template_name",
        type=str,
        help="Name of the template file to read"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Define base directory
    base_dir = "/home/user/templates/"
    
    # Construct the full path by concatenating base directory with template name
    template_path = os.path.join(base_dir, args.template_name)
    
    # Alternative using pathlib (more modern)
    # template_path = Path(base_dir) / args.template_name
    
    try:
        # Read and display the template file content
        with open(template_path, 'r') as file:
            content = file.read()
            print(content)
            
    except FileNotFoundError:
        print(f"Error: Template file '{args.template_name}' not found in {base_dir}", 
              file=sys.stderr)
        sys.exit(1)
        
    except PermissionError:
        print(f"Error: Permission denied when reading '{template_path}'", 
              file=sys.stderr)
        sys.exit(1)
        
    except Exception as e:
        print(f"Error: An unexpected error occurred: {e}", 
              file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
File Manager Backup Tool
Creates a tar.gz backup archive of a source directory.
"""

import os
import sys
import tarfile
import argparse
from datetime import datetime


def create_backup(source_dir, output_dir=None, archive_name=None):
    """
    Create a tar.gz backup archive of a source directory.
    
    Args:
        source_dir (str): Path to the directory to backup
        output_dir (str, optional): Directory where the archive will be saved.
                                   If None, saves in the current directory.
        archive_name (str, optional): Name for the archive file (without extension).
                                      If None, generates a name with timestamp.
    
    Returns:
        str: Path to the created archive file
    
    Raises:
        FileNotFoundError: If source_dir doesn't exist
        NotADirectoryError: If source_dir is not a directory
    """
    # Validate source directory
    if not os.path.exists(source_dir):
        raise FileNotFoundError(f"Source directory '{source_dir}' does not exist")
    
    if not os.path.isdir(source_dir):
        raise NotADirectoryError(f"'{source_dir}' is not a directory")
    
    # Determine output directory
    if output_dir is None:
        output_dir = os.getcwd()
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate archive name if not provided
    if archive_name is None:
        base_name = os.path.basename(os.path.normpath(source_dir))
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"{base_name}_backup_{timestamp}"
    
    # Create full archive path
    archive_path = os.path.join(output_dir, f"{archive_name}.tar.gz")
    
    # Create the tar.gz archive
    try:
        print(f"Creating backup of '{source_dir}'...")
        with tarfile.open(archive_path, "w:gz") as tar:
            tar.add(source_dir, arcname=os.path.basename(source_dir))
        
        # Get file size
        size_bytes = os.path.getsize(archive_path)
        size_mb = size_bytes / (1024 * 1024)
        
        print(f"? Backup created successfully!")
        print(f"  Location: {archive_path}")
        print(f"  Size: {size_mb:.2f} MB")
        return archive_path
    
    except PermissionError as e:
        raise PermissionError(f"Permission denied: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to create backup: {str(e)}")


def create_backup_with_exclusions(source_dir, output_dir=None, archive_name=None, 
                                  exclude_patterns=None):
    """
    Create a tar.gz backup archive with exclusion patterns.
    
    Args:
        source_dir (str): Path to the directory to backup
        output_dir (str, optional): Directory where the archive will be saved
        archive_name (str, optional): Name for the archive file
        exclude_patterns (list, optional): List of patterns to exclude
    
    Returns:
        str: Path to the created archive file
    """
    # Validate source directory
    if not os.path.exists(source_dir):
        raise FileNotFoundError(f"Source directory '{source_dir}' does not exist")
    
    if not os.path.isdir(source_dir):
        raise NotADirectoryError(f"'{source_dir}' is not a directory")
    
    # Determine output directory
    if output_dir is None:
        output_dir = os.getcwd()
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate archive name if not provided
    if archive_name is None:
        base_name = os.path.basename(os.path.normpath(source_dir))
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"{base_name}_backup_{timestamp}"
    
    # Create full archive path
    archive_path = os.path.join(output_dir, f"{archive_name}.tar.gz")
    
    # Create the archive with exclusions
    try:
        print(f"Creating backup of '{source_dir}' with exclusions...")
        
        # Compile exclusion patterns
        if exclude_patterns is None:
            exclude_patterns = []
        
        def is_excluded(file_path):
            """Check if a file path matches any exclusion pattern."""
            for pattern in exclude_patterns:
                if pattern in file_path:
                    return True
            return False
        
        with tarfile.open(archive_path, "w:gz") as tar:
            for root, dirs, files in os.walk(source_dir):
                # Filter directories
                dirs[:] = [d for d in dirs if not is_excluded(os.path.join(root, d))]
                
                # Filter files
                for file in files:
                    file_path = os.path.join(root, file)
                    if not is_excluded(file_path):
                        arcname = os.path.relpath(file_path, os.path.dirname(source_dir))
                        tar.add(file_path, arcname=arcname)
        
        # Get file size
        size_bytes = os.path.getsize(archive_path)
        size_mb = size_bytes / (1024 * 1024)
        
        print(f"? Backup created successfully!")
        print(f"  Location: {archive_path}")
        print(f"  Size: {size_mb:.2f} MB")
        if exclude_patterns:
            print(f"  Excluded patterns: {', '.join(exclude_patterns)}")
        return archive_path
    
    except PermissionError as e:
        raise PermissionError(f"Permission denied: {str(e)}")
    except Exception as e:
        raise Exception(f"Failed to create backup: {str(e)}")


def main():
    """Command-line interface for the backup tool."""
    parser = argparse.ArgumentParser(
        description="Create a tar.gz backup archive of a directory",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s /path/to/project
  %(prog)s /path/to/project -o /backup/location
  %(prog)s /path/to/project -n my_backup_2024
  %(prog)s /path/to/project -e .git __pycache__ *.tmp
  %(prog)s /path/to/project --exclude .git --exclude node_modules
        """
    )
    
    parser.add_argument(
        'source_dir',
        help='Source directory to backup'
    )
    
    parser.add_argument(
        '-o', '--output',
        dest='output_dir',
        help='Output directory for the backup archive (default: current directory)'
    )
    
    parser.add_argument(
        '-n', '--name',
        dest='archive_name',
        help='Name for the archive file (without .tar.gz extension)'
    )
    
    parser.add_argument(
        '-e', '--exclude',
        action='append',
        dest='exclude_patterns',
        help='Patterns to exclude from backup (can be used multiple times)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Show verbose output'
    )
    
    args = parser.parse_args()
    
    try:
        # Choose which function to use based on exclusions
        if args.exclude_patterns:
            if args.verbose:
                print(f"Excluding patterns: {', '.join(args.exclude_patterns)}")
            backup_path = create_backup_with_exclusions(
                source_dir=args.source_dir,
                output_dir=args.output_dir,
                archive_name=args.archive_name,
                exclude_patterns=args.exclude_patterns
            )
        else:
            backup_path = create_backup(
                source_dir=args.source_dir,
                output_dir=args.output_dir,
                archive_name=args.archive_name
            )
        
        sys.exit(0)
        
    except FileNotFoundError as e:
        print(f"? Error: {e}", file=sys.stderr)
        sys.exit(1)
    except NotADirectoryError as e:
        print(f"? Error: {e}", file=sys.stderr)
        sys.exit(1)
    except PermissionError as e:
        print(f"? Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"? Error: {e}", file=sys.stderr)
        sys.exit(1)


# Example usage functions (for testing)
def example_basic_usage():
    """Example of basic usage."""
    print("=== Basic Usage Example ===")
    backup_path = create_backup(".")  # Backup current directory
    return backup_path


def example_custom_usage():
    """Example with custom parameters."""
    print("\n=== Custom Parameters Example ===")
    backup_path = create_backup(
        source_dir="/tmp",
        output_dir="/tmp/backups",
        archive_name="tmp_backup"
    )
    return backup_path


def example_with_exclusions():
    """Example with exclusion patterns."""
    print("\n=== With Exclusions Example ===")
    backup_path = create_backup_with_exclusions(
        source_dir=".",
        output_dir=".",
        archive_name="project_backup",
        exclude_patterns=[".git", "__pycache__", "*.pyc", ".venv"]
    )
    return backup_path


if __name__ == "__main__":
    # If run with no arguments, show examples
    if len(sys.argv) == 1:
        print("File Manager Backup Tool")
        print("=" * 50)
        print("\nTo use from command line:")
        print("  python backup_tool.py /path/to/source")
        print("  python backup_tool.py /path/to/source -o /backup/dir -n my_backup")
        print("  python backup_tool.py /path/to/source -e .git __pycache__")
        print("\nRunning example demonstrations...\n")
        
        try:
            # Run examples
            example_basic_usage()
            example_custom_usage()
            example_with_exclusions()
            
            print("\n" + "=" * 50)
            print("For command-line usage, run with --help for options:")
            print("  python backup_tool.py --help")
        except Exception as e:
            print(f"Example failed: {e}")
    else:
        # Command-line mode
        main()
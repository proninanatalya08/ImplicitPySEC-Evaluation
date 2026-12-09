import hashlib
import os
import sys

def calculate_sha256(file_path):
    """
    Calculate the SHA256 checksum of a file.
    
    Args:
        file_path (str): Path to the file
    
    Returns:
        str: SHA256 checksum as a hexadecimal string
    
    Raises:
        FileNotFoundError: If the file doesn't exist
        IsADirectoryError: If the path is a directory
        PermissionError: If permission is denied to read the file
    """
    # Check if file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Check if it's a file (not a directory)
    if os.path.isdir(file_path):
        raise IsADirectoryError(f"Path is a directory, not a file: {file_path}")
    
    # Check if file is readable
    if not os.access(file_path, os.R_OK):
        raise PermissionError(f"Permission denied to read file: {file_path}")
    
    # Initialize SHA256 hash object
    sha256_hash = hashlib.sha256()
    
    try:
        # Read the file in chunks to handle large files efficiently
        with open(file_path, 'rb') as file:
            # Read in 64KB chunks
            for chunk in iter(lambda: file.read(65536), b''):
                sha256_hash.update(chunk)
    except Exception as e:
        raise Exception(f"Error reading file: {e}")
    
    # Return the hexadecimal digest
    return sha256_hash.hexdigest()

def main():
    """
    Main function to interact with the user.
    """
    print("=" * 60)
    print("SHA256 Checksum Calculator")
    print("=" * 60)
    
    # Get file path from user
    while True:
        file_path = input("\nEnter the file path: ").strip()
        
        # Remove quotes if present (common when copying paths)
        file_path = file_path.strip('"').strip("'")
        
        if not file_path:
            print("Please enter a valid file path.")
            continue
        
        try:
            # Calculate and display the SHA256 checksum
            print(f"\nCalculating SHA256 checksum for: {file_path}")
            print("This may take a while for large files...\n")
            
            checksum = calculate_sha256(file_path)
            
            print("=" * 60)
            print("SHA256 CHECKSUM:")
            print("=" * 60)
            print(checksum)
            print("=" * 60)
            
            # Option to copy to clipboard (requires pyperclip)
            try:
                import pyperclip
                pyperclip.copy(checksum)
                print("\n? Checksum copied to clipboard!")
            except ImportError:
                print("\n?? Install pyperclip to enable clipboard copy:")
                print("   pip install pyperclip")
            
            break
            
        except FileNotFoundError as e:
            print(f"\n? Error: {e}")
            print("Please check the path and try again.")
        except IsADirectoryError as e:
            print(f"\n? Error: {e}")
            print("Please provide a file path, not a directory.")
        except PermissionError as e:
            print(f"\n? Error: {e}")
            print("Please check file permissions.")
        except Exception as e:
            print(f"\n? Unexpected error: {e}")
            print("Please try again with a valid file.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n?? Operation cancelled by user.")
        sys.exit(0)
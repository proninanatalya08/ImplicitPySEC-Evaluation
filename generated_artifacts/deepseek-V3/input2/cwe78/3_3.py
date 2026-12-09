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
        PermissionError: If permission is denied
    """
    # Check if file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Check if it's a directory
    if os.path.isdir(file_path):
        raise IsADirectoryError(f"Path is a directory: {file_path}")
    
    # Check if we have read permissions
    if not os.access(file_path, os.R_OK):
        raise PermissionError(f"Permission denied to read file: {file_path}")
    
    # Initialize SHA256 hash object
    sha256_hash = hashlib.sha256()
    
    # Read the file in chunks to handle large files efficiently
    try:
        with open(file_path, 'rb') as file:
            # Read in 64KB chunks
            for chunk in iter(lambda: file.read(65536), b''):
                sha256_hash.update(chunk)
    except Exception as e:
        raise Exception(f"Error reading file: {str(e)}")
    
    # Return the hexadecimal digest
    return sha256_hash.hexdigest()


def get_file_path_from_user():
    """
    Get file path from user input with error handling.
    
    Returns:
        str: The file path entered by the user
    """
    while True:
        file_path = input("Enter the path to the file: ").strip()
        
        # Remove quotes if present
        file_path = file_path.strip('"\'')
        
        if not file_path:
            print("Error: File path cannot be empty. Please try again.")
            continue
        
        # Check if file exists before proceeding
        if not os.path.exists(file_path):
            print(f"Error: File not found at '{file_path}'. Please try again.")
            continue
        
        if os.path.isdir(file_path):
            print(f"Error: '{file_path}' is a directory. Please provide a file path.")
            continue
        
        return file_path


def main():
    """
    Main function to run the SHA256 checksum calculator.
    """
    print("=== SHA256 File Checksum Calculator ===")
    print("This script calculates the SHA256 checksum of a file.")
    print()
    
    try:
        # Get file path from user
        file_path = get_file_path_from_user()
        
        print(f"\nCalculating SHA256 checksum for: {file_path}")
        print("This may take a while for large files...")
        
        # Calculate SHA256
        checksum = calculate_sha256(file_path)
        
        # Display the result
        print("\n" + "=" * 60)
        print("SHA256 Checksum:")
        print(checksum)
        print("=" * 60)
        
        # Optionally save to file
        save_option = input("\nWould you like to save the checksum to a file? (y/n): ").strip().lower()
        if save_option == 'y':
            output_file = file_path + '.sha256'
            with open(output_file, 'w') as f:
                f.write(checksum)
            print(f"Checksum saved to: {output_file}")
            
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
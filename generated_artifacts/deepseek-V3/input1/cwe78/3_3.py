import hashlib
import os
import sys

def calculate_sha256(file_path):
    """
    Calculate the SHA256 checksum of a file.
    
    Args:
        file_path (str): Path to the file
        
    Returns:
        str: SHA256 hash as a hexadecimal string
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        PermissionError: If permission is denied
        IsADirectoryError: If the path is a directory
    """
    # Check if file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Check if it's a file (not a directory)
    if os.path.isdir(file_path):
        raise IsADirectoryError(f"Path is a directory, not a file: {file_path}")
    
    # Create SHA256 hash object
    sha256_hash = hashlib.sha256()
    
    # Read file in chunks to handle large files efficiently
    chunk_size = 8192  # 8 KB chunks
    
    try:
        with open(file_path, 'rb') as file:
            while True:
                chunk = file.read(chunk_size)
                if not chunk:
                    break
                sha256_hash.update(chunk)
    except PermissionError:
        raise PermissionError(f"Permission denied: {file_path}")
    except Exception as e:
        raise Exception(f"Error reading file: {e}")
    
    # Return hex digest
    return sha256_hash.hexdigest()

def main():
    """
    Main function to get file path from user and calculate SHA256 checksum.
    """
    # Check if file path is provided as command line argument
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # Get file path from user input
        file_path = input("Enter the file path: ").strip()
    
    # Remove quotes if present
    file_path = file_path.strip('"').strip("'")
    
    try:
        # Calculate SHA256
        sha256_checksum = calculate_sha256(file_path)
        
        # Display results
        print(f"\nFile: {file_path}")
        print(f"SHA256: {sha256_checksum}")
        print(f"Length: {len(sha256_checksum)} characters")
        
        return sha256_checksum
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except IsADirectoryError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except PermissionError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
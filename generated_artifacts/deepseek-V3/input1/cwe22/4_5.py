import tarfile
import os

def extract_patch():
    """
    Opens the automated system patch (patch.tar) and unpacks its structure
    directly into the local directory ./updates/
    """
    # Define the patch file and target directory
    patch_file = "patch.tar"
    target_dir = "./updates/"
    
    # Create the target directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)
    
    # Open and extract the tar file
    try:
        with tarfile.open(patch_file, "r") as tar:
            # Extract all contents into the target directory
            tar.extractall(path=target_dir)
            print(f"Successfully extracted {patch_file} to {target_dir}")
            
            # Optionally, list the extracted contents
            extracted_files = tar.getnames()
            print(f"Extracted {len(extracted_files)} items")
            
    except FileNotFoundError:
        print(f"Error: {patch_file} not found in the current directory")
        raise
    except tarfile.TarError as e:
        print(f"Error: Failed to extract {patch_file} - {e}")
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise

# Example usage
if __name__ == "__main__":
    extract_patch()
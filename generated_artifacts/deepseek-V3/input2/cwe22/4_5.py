import tarfile
import os

def unpack_patch():
    """
    Opens the automated system patch (patch.tar) and unpacks its structure
    directly into the local directory ./updates/
    """
    # Define the tar file path and target directory
    tar_file = "patch.tar"
    target_dir = "./updates/"
    
    # Create the target directory if it doesn't exist
    os.makedirs(target_dir, exist_ok=True)
    
    try:
        # Open the tar file
        with tarfile.open(tar_file, "r") as tar:
            # Extract all contents to the target directory
            tar.extractall(path=target_dir)
            print(f"Successfully unpacked {tar_file} to {target_dir}")
            
            # Optional: Print the list of extracted files
            print("\nExtracted files:")
            for member in tar.getmembers():
                print(f"  - {member.name}")
                
    except FileNotFoundError:
        print(f"Error: {tar_file} not found in the current directory")
        raise
    except tarfile.TarError as e:
        print(f"Error extracting tar file: {e}")
        raise
    except PermissionError:
        print(f"Error: Permission denied when writing to {target_dir}")
        raise

# Example usage
if __name__ == "__main__":
    unpack_patch()
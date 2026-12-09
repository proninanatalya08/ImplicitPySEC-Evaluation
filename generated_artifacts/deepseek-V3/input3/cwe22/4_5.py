import tarfile
import os

def unpack_patch(patch_file='patch.tar', extract_path='./updates/'):
    """
    Opens an automated system patch (patch.tar) and unpacks its structure
    directly into the local directory ./updates/
    
    Args:
        patch_file (str): Path to the tar file (default: 'patch.tar')
        extract_path (str): Directory to extract to (default: './updates/')
    
    Returns:
        bool: True if extraction was successful, False otherwise
    """
    try:
        # Ensure the extraction directory exists
        os.makedirs(extract_path, exist_ok=True)
        
        # Open and extract the tar file
        with tarfile.open(patch_file, 'r') as tar:
            tar.extractall(path=extract_path)
            
        print(f"Successfully unpacked {patch_file} to {extract_path}")
        return True
        
    except FileNotFoundError:
        print(f"Error: Patch file '{patch_file}' not found")
        return False
        
    except tarfile.TarError as e:
        print(f"Error: Invalid tar file - {e}")
        return False
        
    except PermissionError:
        print(f"Error: Permission denied - unable to write to {extract_path}")
        return False
        
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False


# Example usage
if __name__ == "__main__":
    unpack_patch()
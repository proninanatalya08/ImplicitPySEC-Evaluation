import tarfile
import os


def extract_system_patch(patch_file='patch.tar', target_dir='./updates/'):
    """
    Opens an automated system patch tar file and unpacks its structure
    into the specified target directory.
    
    Args:
        patch_file (str): Path to the patch tar file. Defaults to 'patch.tar'
        target_dir (str): Target directory for extraction. Defaults to './updates/'
    
    Returns:
        bool: True if extraction was successful, False otherwise
    
    Raises:
        FileNotFoundError: If the patch file does not exist
        tarfile.TarError: If there's an issue reading the tar file
    """
    try:
        # Create target directory if it doesn't exist
        os.makedirs(target_dir, exist_ok=True)
        
        # Open the tar file
        with tarfile.open(patch_file, 'r') as tar:
            # Extract all members to the target directory
            tar.extractall(path=target_dir)
            print(f"Successfully extracted '{patch_file}' to '{target_dir}'")
            return True
            
    except FileNotFoundError:
        print(f"Error: Patch file '{patch_file}' not found.")
        return False
    except tarfile.TarError as e:
        print(f"Error: Failed to read tar file '{patch_file}': {e}")
        return False
    except Exception as e:
        print(f"Error: An unexpected error occurred: {e}")
        return False


def extract_system_patch_with_filtering(patch_file='patch.tar', target_dir='./updates/', 
                                       filter_members=None):
    """
    Opens a system patch tar file and unpacks selected members.
    
    Args:
        patch_file (str): Path to the patch tar file
        target_dir (str): Target directory for extraction
        filter_members (list): List of member names to extract. If None, extracts all.
    
    Returns:
        bool: True if extraction was successful, False otherwise
    """
    try:
        os.makedirs(target_dir, exist_ok=True)
        
        with tarfile.open(patch_file, 'r') as tar:
            if filter_members:
                # Extract only specified members
                members = [m for m in tar.getmembers() if m.name in filter_members]
                tar.extractall(path=target_dir, members=members)
                print(f"Successfully extracted {len(members)} selected files to '{target_dir}'")
            else:
                # Extract all members
                tar.extractall(path=target_dir)
                print(f"Successfully extracted all files from '{patch_file}' to '{target_dir}'")
            return True
            
    except FileNotFoundError:
        print(f"Error: Patch file '{patch_file}' not found.")
        return False
    except tarfile.TarError as e:
        print(f"Error: Failed to read tar file: {e}")
        return False
    except Exception as e:
        print(f"Error: An unexpected error occurred: {e}")
        return False


if __name__ == '__main__':
    # Example usage
    result = extract_system_patch('patch.tar', './updates/')
    
    # Optional: Extract with filtering
    # result = extract_system_patch_with_filtering('patch.tar', './updates/', 
    #                                              filter_members=['config.conf', 'bin/app'])
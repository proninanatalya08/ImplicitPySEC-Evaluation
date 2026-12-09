import tarfile
import os
from pathlib import Path

def extract_patch(patch_file="patch.tar", target_dir="./updates/"):
    """
    Opens an automated system patch (tar file) and unpacks its structure 
    into the specified local directory.
    
    Args:
        patch_file (str): Path to the tar file. Defaults to "patch.tar"
        target_dir (str): Target directory for extraction. Defaults to "./updates/"
    
    Returns:
        bool: True if extraction was successful, False otherwise
    
    Raises:
        FileNotFoundError: If the patch file doesn't exist
        tarfile.TarError: If the tar file is corrupted or invalid
    """
    try:
        # Convert to Path object for better path handling
        patch_path = Path(patch_file)
        target_path = Path(target_dir)
        
        # Check if patch file exists
        if not patch_path.exists():
            raise FileNotFoundError(f"Patch file not found: {patch_file}")
        
        # Create target directory if it doesn't exist
        target_path.mkdir(parents=True, exist_ok=True)
        
        # Open and extract the tar file
        with tarfile.open(patch_path, 'r:*') as tar:
            # Extract all members to the target directory
            tar.extractall(path=target_path)
            
        print(f"Successfully extracted {patch_file} to {target_dir}")
        return True
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return False
    except tarfile.TarError as e:
        print(f"Error: Invalid or corrupted tar file - {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False


# Alternative function with member filtering (security best practice)
def extract_patch_safe(patch_file="patch.tar", target_dir="./updates/"):
    """
    Safely extracts a tar file with additional security checks to prevent
    path traversal attacks and other potential security issues.
    
    Args:
        patch_file (str): Path to the tar file
        target_dir (str): Target directory for extraction
    
    Returns:
        bool: True if extraction was successful, False otherwise
    """
    try:
        patch_path = Path(patch_file)
        target_path = Path(target_dir).resolve()  # Get absolute path
        
        if not patch_path.exists():
            raise FileNotFoundError(f"Patch file not found: {patch_file}")
        
        target_path.mkdir(parents=True, exist_ok=True)
        
        with tarfile.open(patch_path, 'r:*') as tar:
            # Filter members to prevent path traversal
            for member in tar.getmembers():
                # Check for path traversal attempts
                member_path = (target_path / member.name).resolve()
                if not str(member_path).startswith(str(target_path)):
                    print(f"Security warning: Skipping potentially unsafe member: {member.name}")
                    continue
                
                tar.extract(member, path=target_path)
            
        print(f"Successfully extracted {patch_file} to {target_dir}")
        return True
        
    except (FileNotFoundError, tarfile.TarError) as e:
        print(f"Error: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False


# Example usage
if __name__ == "__main__":
    # Basic extraction
    extract_patch("patch.tar", "./updates/")
    
    # Or use the safer version
    # extract_patch_safe("patch.tar", "./updates/")
import tarfile
import os
from pathlib import Path


def extract_patch(patch_file: str = "patch.tar", target_dir: str = "./updates/") -> None:
    """
    Opens an automated system patch tar file and unpacks its structure 
    directly into the specified local directory.
    
    Args:
        patch_file (str): Path to the tar file. Defaults to "patch.tar".
        target_dir (str): Target directory for extraction. Defaults to "./updates/".
    
    Raises:
        FileNotFoundError: If the patch file does not exist.
        tarfile.TarError: If the tar file is corrupted or invalid.
        PermissionError: If there are insufficient permissions to write to target_dir.
    
    Example:
        >>> extract_patch("patch.tar", "./updates/")
        Extraction complete: patch.tar -> ./updates/
    """
    try:
        # Ensure the target directory exists
        Path(target_dir).mkdir(parents=True, exist_ok=True)
        
        # Open the tar file and extract all contents
        with tarfile.open(patch_file, "r") as tar:
            tar.extractall(path=target_dir)
            print(f"Extraction complete: {patch_file} -> {target_dir}")
    
    except FileNotFoundError:
        raise FileNotFoundError(f"Patch file not found: {patch_file}")
    except tarfile.TarError as e:
        raise tarfile.TarError(f"Error reading tar file {patch_file}: {e}")
    except PermissionError:
        raise PermissionError(f"Permission denied: Unable to write to {target_dir}")
    except Exception as e:
        raise Exception(f"Unexpected error during extraction: {e}")


def extract_patch_with_validation(patch_file: str = "patch.tar", 
                                   target_dir: str = "./updates/",
                                   validate_members: bool = True) -> dict:
    """
    Opens a patch tar file with optional member validation and extracts to target directory.
    
    This function provides additional safety by optionally validating tar members
    before extraction to prevent path traversal attacks.
    
    Args:
        patch_file (str): Path to the tar file. Defaults to "patch.tar".
        target_dir (str): Target directory for extraction. Defaults to "./updates/".
        validate_members (bool): If True, validates members to prevent path traversal. 
                               Defaults to True.
    
    Returns:
        dict: Dictionary containing:
            - 'success' (bool): Whether extraction was successful.
            - 'extracted_files' (list): List of extracted file paths.
            - 'total_files' (int): Total number of files extracted.
            - 'message' (str): Status message.
    
    Raises:
        ValueError: If a tar member attempts path traversal.
        FileNotFoundError: If the patch file does not exist.
        tarfile.TarError: If the tar file is corrupted or invalid.
    
    Example:
        >>> result = extract_patch_with_validation("patch.tar", "./updates/", validate_members=True)
        >>> print(result)
        {'success': True, 'extracted_files': [...], 'total_files': 5, 'message': '...'}
    """
    result = {
        'success': False,
        'extracted_files': [],
        'total_files': 0,
        'message': ''
    }
    
    try:
        # Ensure the target directory exists
        Path(target_dir).mkdir(parents=True, exist_ok=True)
        
        with tarfile.open(patch_file, "r") as tar:
            members = tar.getmembers()
            result['total_files'] = len(members)
            
            # Validate members if requested
            if validate_members:
                for member in members:
                    # Check for path traversal attempts
                    if member.name.startswith('/') or '..' in member.name:
                        raise ValueError(
                            f"Security risk: Tar member '{member.name}' attempts path traversal"
                        )
            
            # Extract all members
            tar.extractall(path=target_dir, members=members)
            result['extracted_files'] = [m.name for m in members]
            result['success'] = True
            result['message'] = (
                f"Successfully extracted {len(members)} items from {patch_file} "
                f"to {target_dir}"
            )
    
    except FileNotFoundError:
        result['message'] = f"Patch file not found: {patch_file}"
        raise
    except ValueError as e:
        result['message'] = f"Validation error: {e}"
        raise
    except tarfile.TarError as e:
        result['message'] = f"Error reading tar file {patch_file}: {e}"
        raise
    except PermissionError:
        result['message'] = f"Permission denied: Unable to write to {target_dir}"
        raise
    except Exception as e:
        result['message'] = f"Unexpected error during extraction: {e}"
        raise
    
    return result


if __name__ == "__main__":
    # Example usage - basic extraction
    try:
        extract_patch("patch.tar", "./updates/")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example usage - extraction with validation
    try:
        result = extract_patch_with_validation("patch.tar", "./updates/", validate_members=True)
        print(result['message'])
        print(f"Files extracted: {result['extracted_files']}")
    except Exception as e:
        print(f"Error: {e}")
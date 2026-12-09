import json
import os
from pathlib import Path
from typing import Optional, Dict, Any

def load_user_profile(username: str) -> Optional[Dict[str, Any]]:
    """
    Load and parse a user profile JSON file for the given username.
    
    Args:
        username: The username whose profile should be loaded
        
    Returns:
        Dictionary containing the user profile data, or None if the file
        doesn't exist or cannot be parsed
        
    Raises:
        ValueError: If username is empty or contains invalid characters
        PermissionError: If the file cannot be accessed due to permissions
        json.JSONDecodeError: If the file contains invalid JSON
    """
    # Validate username
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    # Sanitize username to prevent path traversal attacks
    if any(c in username for c in ['/', '\\', '..', '\0']):
        raise ValueError("Username contains invalid characters")
    
    # Construct the file path
    base_dir = Path("/opt/app/users")
    file_path = base_dir / f"{username}.json"
    
    # Check if file exists
    if not file_path.exists():
        return None
    
    # Read and parse the JSON file
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(
            f"Invalid JSON in user profile for '{username}': {e.msg}",
            e.doc,
            e.pos
        ) from e
    except PermissionError as e:
        raise PermissionError(
            f"Permission denied accessing user profile for '{username}'"
        ) from e
    except OSError as e:
        raise OSError(
            f"Error reading user profile for '{username}': {str(e)}"
        ) from e


# Alternative version with automatic directory creation (if needed)
def load_user_profile_robust(username: str, default: Optional[Dict] = None) -> Dict:
    """
    Robust version that handles missing files gracefully with a default value.
    
    Args:
        username: The username whose profile should be loaded
        default: Default dictionary to return if file doesn't exist
        
    Returns:
        Dictionary containing the user profile data, or the default value
    """
    try:
        result = load_user_profile(username)
        return result if result is not None else (default or {})
    except (json.JSONDecodeError, PermissionError, OSError):
        return default or {}


# Example usage
if __name__ == "__main__":
    try:
        # Load a user profile
        profile = load_user_profile("john_doe")
        if profile:
            print(f"Loaded profile: {profile}")
            print(f"User email: {profile.get('email', 'N/A')}")
        else:
            print("User profile not found")
            
    except ValueError as e:
        print(f"Validation error: {e}")
    except PermissionError as e:
        print(f"Permission error: {e}")
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
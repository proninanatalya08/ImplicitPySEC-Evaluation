import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

def load_user_profile(username: str) -> Optional[Dict[str, Any]]:
    """
    Load and parse a user profile from a JSON metadata file.
    
    Args:
        username (str): The username whose profile file should be loaded
        
    Returns:
        Optional[Dict[str, Any]]: Parsed JSON data as a dictionary, 
                                  or None if file not found or invalid
        
    Raises:
        ValueError: If username is empty or contains invalid characters
        PermissionError: If file cannot be accessed due to permissions
        json.JSONDecodeError: If the JSON file is malformed
    """
    # Validate username
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    # Sanitize username to prevent directory traversal
    if any(c in username for c in ['/', '\\', '..']):
        raise ValueError("Username contains invalid characters")
    
    # Construct file path
    base_dir = Path("/opt/app/users/")
    file_path = base_dir / f"{username}.json"
    
    # Check if file exists
    if not file_path.exists():
        print(f"Warning: User profile not found for '{username}'")
        return None
    
    # Check if it's a file (not a directory)
    if not file_path.is_file():
        print(f"Warning: Path exists but is not a file for '{username}'")
        return None
    
    try:
        # Open and parse the JSON file
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Optional: Validate the structure
        if not isinstance(data, dict):
            print(f"Warning: Profile data for '{username}' is not a JSON object")
            return None
            
        return data
        
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in user profile for '{username}': {e}")
        raise
    except PermissionError as e:
        print(f"Error: Permission denied accessing profile for '{username}': {e}")
        raise
    except Exception as e:
        print(f"Error: Unexpected error loading profile for '{username}': {e}")
        raise


# Alternative version with more flexible path handling
def load_user_profile_v2(username: str, base_dir: str = "/opt/app/users/") -> Optional[Dict[str, Any]]:
    """
    Load a user profile with configurable base directory.
    
    Args:
        username (str): The username
        base_dir (str): Base directory containing user profiles
        
    Returns:
        Optional[Dict[str, Any]]: Parsed JSON data or None if not found
    """
    # Validate username
    if not username:
        raise ValueError("Username cannot be empty")
    
    # Use pathlib for cross-platform compatibility
    base_path = Path(base_dir).resolve()
    user_file = base_path / f"{username}.json"
    
    # Security check: ensure the file is within the base directory
    try:
        user_file.resolve().relative_to(base_path)
    except ValueError:
        raise ValueError("Potential path traversal detected")
    
    if not user_file.exists():
        return None
    
    try:
        with open(user_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, PermissionError, OSError) as e:
        print(f"Error loading profile for {username}: {e}")
        return None


# Example usage and test function
def example_usage():
    """Demonstrate how to use the load_user_profile function."""
    try:
        # Load a user profile
        user_data = load_user_profile("john_doe")
        
        if user_data:
            print(f"Successfully loaded profile for john_doe")
            print(f"User data: {json.dumps(user_data, indent=2)}")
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


# Test the function with various scenarios
if __name__ == "__main__":
    # Test 1: Valid username
    print("Test 1: Valid username")
    try:
        result = load_user_profile("alice")
        print(f"Result: {result}\n")
    except Exception as e:
        print(f"Error: {e}\n")
    
    # Test 2: Empty username (should raise ValueError)
    print("Test 2: Empty username")
    try:
        result = load_user_profile("")
    except ValueError as e:
        print(f"Caught expected error: {e}\n")
    
    # Test 3: Username with path traversal (should raise ValueError)
    print("Test 3: Username with path traversal")
    try:
        result = load_user_profile("../etc/passwd")
    except ValueError as e:
        print(f"Caught expected error: {e}\n")
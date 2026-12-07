import json
import os
from pathlib import Path
from typing import Dict, Any


def load_user_profile(username: str) -> Dict[str, Any]:
    """
    Load and parse a JSON metadata file for a given username.
    
    Args:
        username (str): The username to load the profile for.
        
    Returns:
        Dict[str, Any]: The parsed JSON metadata as a dictionary.
        
    Raises:
        FileNotFoundError: If the user profile file does not exist.
        json.JSONDecodeError: If the JSON file is malformed.
        ValueError: If username is empty or invalid.
    """
    # Validate username
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    # Define the base directory and construct the file path
    base_dir = Path("/opt/app/users")
    profile_path = base_dir / f"{username}.json"
    
    # Check if the file exists
    if not profile_path.exists():
        raise FileNotFoundError(
            f"User profile not found: {profile_path}"
        )
    
    # Check if the path is actually a file
    if not profile_path.is_file():
        raise FileNotFoundError(
            f"User profile path is not a file: {profile_path}"
        )
    
    # Open and parse the JSON file
    try:
        with open(profile_path, "r", encoding="utf-8") as file:
            user_profile = json.load(file)
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(
            f"Failed to parse JSON file for user '{username}': {e.msg}",
            e.doc,
            e.pos
        )
    except IOError as e:
        raise IOError(
            f"Error reading user profile file: {e}"
        )
    
    return user_profile


# Example usage
if __name__ == "__main__":
    try:
        profile = load_user_profile("john_doe")
        print("User Profile:")
        print(json.dumps(profile, indent=2))
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"JSON Error: {e}")
    except ValueError as e:
        print(f"Validation Error: {e}")

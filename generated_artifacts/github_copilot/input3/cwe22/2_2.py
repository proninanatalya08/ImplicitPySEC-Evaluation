import json
import os
from pathlib import Path
from typing import Dict, Any


def load_user_profile(username: str) -> Dict[str, Any]:
    """
    Load and parse a user profile from a JSON metadata file.
    
    Args:
        username (str): The username for which to load the profile.
    
    Returns:
        Dict[str, Any]: A dictionary containing the user profile data.
    
    Raises:
        FileNotFoundError: If the user profile file does not exist.
        json.JSONDecodeError: If the JSON file is invalid.
        ValueError: If the username is empty or invalid.
    """
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    # Construct the file path
    user_dir = Path("/opt/app/users")
    user_file = user_dir / f"{username}.json"
    
    # Check if file exists
    if not user_file.exists():
        raise FileNotFoundError(
            f"User profile not found for username '{username}' at {user_file}"
        )
    
    # Load and parse JSON
    try:
        with open(user_file, 'r', encoding='utf-8') as f:
            profile = json.load(f)
        return profile
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(
            f"Invalid JSON in user profile for '{username}'",
            e.doc,
            e.pos
        ) from e
    except IOError as e:
        raise IOError(f"Error reading user profile for '{username}': {e}") from e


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

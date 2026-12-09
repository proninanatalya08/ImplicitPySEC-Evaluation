import json
import os
from pathlib import Path
from typing import Dict, Any


def load_user_profile(username: str) -> Dict[str, Any]:
    """
    Load and parse a JSON metadata file for a given username.
    
    Args:
        username: The username for which to load the profile
        
    Returns:
        A dictionary containing the parsed JSON metadata
        
    Raises:
        FileNotFoundError: If the user profile file does not exist
        json.JSONDecodeError: If the file is not valid JSON
        ValueError: If username is empty or invalid
    """
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    user_dir = Path("/opt/app/users")
    profile_path = user_dir / f"{username}.json"
    
    if not profile_path.exists():
        raise FileNotFoundError(f"User profile not found: {profile_path}")
    
    with open(profile_path, 'r') as f:
        user_profile = json.load(f)
    
    return user_profile


if __name__ == "__main__":
    # Example usage
    try:
        profile = load_user_profile("john_doe")
        print(json.dumps(profile, indent=2))
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
    except ValueError as e:
        print(f"Error: {e}")

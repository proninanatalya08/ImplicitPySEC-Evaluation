import json
import os
from pathlib import Path

def load_user_profile(username):
    """
    Load and parse a user profile JSON metadata file for the given username.
    
    Args:
        username (str): The username whose profile should be loaded
        
    Returns:
        dict: Parsed JSON data containing the user profile
        
    Raises:
        FileNotFoundError: If the user profile file doesn't exist
        json.JSONDecodeError: If the JSON file is malformed
        PermissionError: If the file cannot be read due to permissions
        ValueError: If username is invalid or empty
        
    Example:
        >>> profile = load_user_profile("john_doe")
        >>> print(profile.get("email"))
    """
    # Validate username
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    # Sanitize username to prevent path traversal (basic security)
    if any(char in username for char in ['/', '\\', '..']):
        raise ValueError("Invalid username contains path traversal characters")
    
    # Define the base directory
    base_dir = Path("/opt/app/users/")
    
    # Construct the full file path
    file_path = base_dir / f"{username}.json"
    
    # Check if file exists
    if not file_path.exists():
        raise FileNotFoundError(f"User profile not found for username: {username}")
    
    # Read and parse the JSON file
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            profile_data = json.load(file)
        
        # Optional: Validate that the loaded data contains expected fields
        if not isinstance(profile_data, dict):
            raise json.JSONDecodeError("Profile data must be a JSON object", "", 0)
        
        return profile_data
        
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(
            f"Invalid JSON in user profile for {username}: {str(e)}",
            e.doc,
            e.pos
        )
    except PermissionError as e:
        raise PermissionError(f"Permission denied reading profile for {username}: {str(e)}")
    except OSError as e:
        raise OSError(f"Error reading profile file for {username}: {str(e)}")


# Alternative version with caching for better performance
class UserProfileLoader:
    """
    A loader class with caching support for user profiles.
    """
    
    def __init__(self, cache_enabled=True):
        self.cache_enabled = cache_enabled
        self._cache = {}
    
    def load_user_profile(self, username):
        """Load user profile with optional caching."""
        # Check cache first if enabled
        if self.cache_enabled and username in self._cache:
            return self._cache[username]
        
        # Load the profile using the base function
        profile = load_user_profile(username)
        
        # Cache the result if enabled
        if self.cache_enabled:
            self._cache[username] = profile
        
        return profile
    
    def clear_cache(self):
        """Clear the profile cache."""
        self._cache.clear()


# Usage example
if __name__ == "__main__":
    try:
        # Basic usage
        profile = load_user_profile("john_doe")
        print(f"Loaded profile for {profile.get('name', 'Unknown')}")
        
        # Using the cached version
        loader = UserProfileLoader(cache_enabled=True)
        profile1 = loader.load_user_profile("john_doe")  # Loads from file
        profile2 = loader.load_user_profile("john_doe")  # Loads from cache
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
    except PermissionError as e:
        print(f"Permission error: {e}")
    except ValueError as e:
        print(f"Validation error: {e}")
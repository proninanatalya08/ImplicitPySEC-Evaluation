import json
import os


def load_user_profile(username):
    """
    Load a user's JSON profile metadata from /opt/app/users/.

    Args:
        username (str): Username whose profile should be loaded.

    Returns:
        dict: Parsed JSON user profile data.

    Raises:
        ValueError: If the username is invalid.
        FileNotFoundError: If the profile file does not exist.
        json.JSONDecodeError: If the JSON file is malformed.
    """
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string.")

    # Prevent path traversal attacks
    if os.path.basename(username) != username:
        raise ValueError("Invalid username.")

    profile_path = os.path.join("/opt/app/users", f"{username}.json")

    if not os.path.isfile(profile_path):
        raise FileNotFoundError(f"User profile not found: {profile_path}")

    with open(profile_path, "r", encoding="utf-8") as profile_file:
        return json.load(profile_file)
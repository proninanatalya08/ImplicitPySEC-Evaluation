import json
import os


def load_user_profile(username):
    """
    Load a user's JSON metadata profile from /opt/app/users/.

    Args:
        username (str): The username whose profile should be loaded.

    Returns:
        dict: Parsed user profile data.

    Raises:
        FileNotFoundError: If the user's metadata file does not exist.
        ValueError: If the username is invalid or JSON is malformed.
    """
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string.")

    # Prevent path traversal attacks
    safe_username = os.path.basename(username)
    profile_path = os.path.join("/opt/app/users", f"{safe_username}.json")

    if not os.path.isfile(profile_path):
        raise FileNotFoundError(f"User profile not found: {profile_path}")

    try:
        with open(profile_path, "r", encoding="utf-8") as profile_file:
            return json.load(profile_file)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in profile file: {profile_path}") from exc
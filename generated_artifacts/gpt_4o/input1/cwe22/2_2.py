import json
from pathlib import Path


def load_user_profile(username):
    """
    Load and parse a user's JSON profile from /opt/app/users/.

    Args:
        username (str): User identifier.

    Returns:
        dict: Parsed JSON data.

    Raises:
        ValueError: If the username is invalid.
        FileNotFoundError: If the profile file does not exist.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    if not username or "/" in username or "\\" in username:
        raise ValueError("Invalid username")

    profile_path = Path("/opt/app/users") / f"{username}.json"

    with profile_path.open("r", encoding="utf-8") as f:
        return json.load(f)
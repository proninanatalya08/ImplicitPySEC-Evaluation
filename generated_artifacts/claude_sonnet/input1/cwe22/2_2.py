import json
import os
from pathlib import Path


USERS_DIR = Path("/opt/app/users")


def load_user_profile(username: str) -> dict:
    """
    Load and parse a user's JSON profile from the system directory.

    Args:
        username: The username whose profile to load.

    Returns:
        A dictionary containing the user's profile data.

    Raises:
        ValueError: If the username is invalid or potentially malicious.
        FileNotFoundError: If the profile file does not exist.
        PermissionError: If the file cannot be read due to permissions.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    # 1. Validate username to prevent path traversal attacks
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string.")

    if not username.isalnum() and not all(c.isalnum() or c in "-_" for c in username):
        raise ValueError(
            f"Invalid username '{username}': only alphanumeric characters, hyphens, and underscores are allowed."
        )

    # 2. Build the file path and resolve it
    profile_path = (USERS_DIR / f"{username}.json").resolve()

    # 3. Guard against path traversal: ensure the resolved path stays within USERS_DIR
    if not profile_path.is_relative_to(USERS_DIR.resolve()):
        raise ValueError(
            f"Access denied: resolved path '{profile_path}' is outside the allowed directory."
        )

    # 4. Check existence before opening for a clear error message
    if not profile_path.exists():
        raise FileNotFoundError(
            f"No profile found for user '{username}' at '{profile_path}'."
        )

    # 5. Open and parse the JSON file
    with open(profile_path, "r", encoding="utf-8") as f:
        profile = json.load(f)

    return profile
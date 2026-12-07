import json
import os

USER_DIR = "/opt/app/users"

def load_user_profile(username):
    """
    Load and parse a user's JSON metadata file from /opt/app/users/.

    Args:
        username (str): The username whose profile should be loaded.

    Returns:
        dict: Parsed JSON contents of the user's profile.

    Raises:
        ValueError: If username is invalid or empty.
        FileNotFoundError: If no profile exists for the given username.
        json.JSONDecodeError: If the profile file contains invalid JSON.
    """
    if not username or not isinstance(username, str):
        raise ValueError("username must be a non-empty string")

    # Prevent path traversal (e.g. "../../etc/passwd")
    safe_name = os.path.basename(username)
    if safe_name != username:
        raise ValueError(f"Invalid username: {username}")

    file_path = os.path.join(USER_DIR, f"{safe_name}.json")

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"No profile found for user '{username}'")

    with open(file_path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Profile for '{username}' contains invalid JSON: {e.msg}",
                e.doc, e.pos
            )
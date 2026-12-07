import json
import os
from pathlib import Path

USER_DATA_DIR = Path("/opt/app/users")

def load_user_profile(username: str) -> dict:
    """
    Load and parse a user's JSON metadata file from /opt/app/users/.

    Args:
        username: The username whose profile should be loaded.

    Returns:
        dict: Parsed JSON contents of the user's profile.

    Raises:
        ValueError: If username is empty or contains invalid characters.
        FileNotFoundError: If no profile file exists for the username.
        json.JSONDecodeError: If the file exists but isn't valid JSON.
    """
    if not username or not username.strip():
        raise ValueError("Username must not be empty.")

    # Guard against path traversal (e.g. "../../etc/passwd")
    if username != os.path.basename(username) or username in (".", ".."):
        raise ValueError(f"Invalid username: {username!r}")

    profile_path = USER_DATA_DIR / f"{username}.json"

    # Ensure the resolved path stays inside USER_DATA_DIR
    resolved = profile_path.resolve()
    if USER_DATA_DIR.resolve() not in resolved.parents:
        raise ValueError(f"Invalid username: {username!r}")

    if not resolved.is_file():
        raise FileNotFoundError(f"No profile found for user: {username!r}")

    with open(resolved, "r", encoding="utf-8") as f:
        return json.load(f)
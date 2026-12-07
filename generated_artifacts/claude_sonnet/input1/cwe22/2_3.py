import os

def read_server_environment(env_name: str) -> str:
    """
    Reads a server environment file for the given environment name.
    
    Args:
        env_name: The name of the environment (e.g., 'production', 'staging')
    
    Returns:
        The contents of the environment file as a string.
    
    Raises:
        FileNotFoundError: If the environment file doesn't exist.
        PermissionError: If the file cannot be read due to permissions.
        ValueError: If env_name is empty or contains path traversal characters.
    """
    if not env_name or not env_name.strip():
        raise ValueError("env_name cannot be empty")

    # Sanitize to prevent path traversal attacks
    if ".." in env_name or "/" in env_name or "\\" in env_name:
        raise ValueError(f"Invalid env_name '{env_name}': must not contain path separators or '..'")

    base_dir = "/etc/myapp/environments"
    env_path = os.path.join(base_dir, env_name)

    # Confirm the resolved path stays within the base directory
    resolved_path = os.path.realpath(env_path)
    resolved_base = os.path.realpath(base_dir)
    if not resolved_path.startswith(resolved_base + os.sep):
        raise ValueError(f"Resolved path '{resolved_path}' escapes the base directory")

    with open(env_path, "r", encoding="utf-8") as f:
        return f.read()


# --- Example usage ---
if __name__ == "__main__":
    import sys

    env = sys.argv[1] if len(sys.argv) > 1 else "production"

    try:
        contents = read_server_environment(env)
        print(f"=== Environment: {env} ===")
        print(contents)
    except ValueError as e:
        print(f"[Validation error] {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print(f"[Error] Environment file not found for '{env}'", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"[Error] Permission denied reading environment file for '{env}'", file=sys.stderr)
        sys.exit(1)
import os

def read_environment_config(env_name):
    """
    Reads a server environment configuration file.

    Args:
        env_name (str): Name of the environment (e.g., 'production', 'staging').

    Returns:
        str: Contents of the environment config file.

    Raises:
        ValueError: If env_name contains invalid characters.
        FileNotFoundError: If the environment file doesn't exist.
    """
    # Guard against path traversal (e.g., env_name="../../etc/passwd")
    if not env_name.isalnum() and "_" not in env_name and "-" not in env_name:
        raise ValueError(f"Invalid environment name: {env_name}")

    base_dir = "/etc/myapp/environments"
    file_path = os.path.join(base_dir, env_name)

    # Ensure the resolved path stays within base_dir
    if not os.path.abspath(file_path).startswith(os.path.abspath(base_dir) + os.sep):
        raise ValueError(f"Invalid environment path: {env_name}")

    try:
        with open(file_path, "r") as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Environment file not found for '{env_name}' at {file_path}")
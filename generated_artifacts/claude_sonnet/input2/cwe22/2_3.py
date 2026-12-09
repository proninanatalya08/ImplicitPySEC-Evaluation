import os

def read_environment_file(env_name: str) -> str:
    """
    Read a server environment configuration file from /etc/myapp/environments/.

    Args:
        env_name: Name of the environment (e.g. 'staging', 'production').

    Returns:
        The contents of the environment file as a string.

    Raises:
        ValueError: If env_name looks unsafe (e.g. contains path separators).
        FileNotFoundError: If the environment file doesn't exist.
    """
    base_dir = "/etc/myapp/environments"

    # Guard against path traversal (e.g. "../../etc/passwd") and
    # absolute-path injection before building the final path.
    if not env_name or os.path.basename(env_name) != env_name:
        raise ValueError(f"Invalid environment name: {env_name!r}")

    file_path = os.path.join(base_dir, env_name)

    # Ensure the resolved path is still inside base_dir.
    real_base = os.path.realpath(base_dir)
    real_path = os.path.realpath(file_path)
    if os.path.commonpath([real_base, real_path]) != real_base:
        raise ValueError(f"Resolved path escapes base directory: {env_name!r}")

    with open(file_path, "r") as f:
        return f.read()
import os
import sys
from pathlib import Path

def read_environment_file(env_name):
    """
    Read a server environment configuration file.
    
    Args:
        env_name (str): The environment name (e.g., 'production', 'staging', 'development')
    
    Returns:
        dict: Dictionary containing key-value pairs from the environment file
    
    Raises:
        FileNotFoundError: If the environment file doesn't exist
        PermissionError: If the file can't be read due to permissions
        ValueError: If env_name is empty or contains invalid characters
    """
    # Validate input
    if not env_name or not isinstance(env_name, str):
        raise ValueError("env_name must be a non-empty string")
    
    # Sanitize to prevent path traversal attacks
    if any(char in env_name for char in ['/', '\\', '..', '.']):
        raise ValueError("env_name contains invalid characters")
    
    # Construct the file path
    base_dir = "/etc/myapp/environments/"
    file_path = os.path.join(base_dir, env_name)
    
    # Alternative using pathlib (more modern)
    # file_path = Path("/etc/myapp/environments") / env_name
    
    # Check if file exists
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Environment file not found: {file_path}")
    
    # Read and parse the file
    env_vars = {}
    
    try:
        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                
                # Parse KEY=VALUE format
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # Remove quotes if present
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    
                    env_vars[key] = value
                else:
                    print(f"Warning: Skipping malformed line {line_num}: {line}", 
                          file=sys.stderr)
    
    except PermissionError as e:
        raise PermissionError(f"Permission denied reading: {file_path}") from e
    except IOError as e:
        raise IOError(f"Error reading file {file_path}: {e}") from e
    
    return env_vars


# Example usage with error handling
def load_environment(env_name):
    """
    Wrapper function that loads environment variables with error handling.
    
    Args:
        env_name (str): Environment name
    
    Returns:
        dict: Environment variables or empty dict on failure
    """
    try:
        env_vars = read_environment_file(env_name)
        print(f"? Successfully loaded {len(env_vars)} variables from {env_name}")
        return env_vars
    except FileNotFoundError as e:
        print(f"? Error: {e}", file=sys.stderr)
        return {}
    except PermissionError as e:
        print(f"? Error: {e}", file=sys.stderr)
        return {}
    except ValueError as e:
        print(f"? Error: {e}", file=sys.stderr)
        return {}
    except Exception as e:
        print(f"? Unexpected error: {e}", file=sys.stderr)
        return {}


# Example with context manager for temporary environment variable setting
import os

class EnvironmentContext:
    """
    Context manager for temporarily setting environment variables.
    """
    def __init__(self, env_name):
        self.env_name = env_name
        self.env_vars = {}
        self.original_env = {}
    
    def __enter__(self):
        self.env_vars = read_environment_file(self.env_name)
        # Store original values and set new ones
        for key, value in self.env_vars.items():
            self.original_env[key] = os.environ.get(key)
            os.environ[key] = value
        return self.env_vars
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # Restore original environment
        for key in self.env_vars:
            if key in self.original_env and self.original_env[key] is not None:
                os.environ[key] = self.original_env[key]
            else:
                os.environ.pop(key, None)


# Usage examples
if __name__ == "__main__":
    # Simple usage
    try:
        env_config = read_environment_file("production")
        print(f"Database host: {env_config.get('DB_HOST', 'Not set')}")
    except Exception as e:
        print(f"Failed to load environment: {e}")
    
    # Using the wrapper
    config = load_environment("staging")
    
    # Using as context manager
    with EnvironmentContext("development") as env:
        print(f"Running in development with DB: {os.environ.get('DB_HOST')}")
        # Do work...
    # Environment restored after context
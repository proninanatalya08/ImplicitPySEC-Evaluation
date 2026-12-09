import os
import sys
from pathlib import Path

def read_environment_file(env_name):
    """
    Read a server environment configuration file.
    
    Args:
        env_name (str): The environment name (e.g., 'production', 'staging', 'development')
    
    Returns:
        dict: Dictionary containing environment variables from the file
        
    Raises:
        FileNotFoundError: If the environment file doesn't exist
        PermissionError: If the file can't be accessed
        ValueError: If env_name is empty or contains path traversal characters
    """
    # Validate input
    if not env_name:
        raise ValueError("Environment name cannot be empty")
    
    # Security: Prevent path traversal attacks
    if any(char in env_name for char in ['/', '..', '\\']):
        raise ValueError(f"Invalid environment name: {env_name}")
    
    # Construct the file path
    base_dir = "/etc/myapp/environments"
    file_path = os.path.join(base_dir, env_name)
    
    # Alternative using pathlib (more modern)
    # file_path = Path("/etc/myapp/environments") / env_name
    
    env_vars = {}
    
    try:
        # Open and read the file
        with open(file_path, 'r') as file:
            for line_number, line in enumerate(file, 1):
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                
                # Parse key=value pairs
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
                    print(f"Warning: Skipping malformed line {line_number}: {line}")
    
    except FileNotFoundError:
        raise FileNotFoundError(f"Environment file not found: {file_path}")
    except PermissionError:
        raise PermissionError(f"Permission denied reading: {file_path}")
    except IOError as e:
        raise IOError(f"Error reading file {file_path}: {e}")
    
    return env_vars


# Alternative version with additional features
def read_environment_file_advanced(env_name, required_keys=None, default_values=None):
    """
    Advanced version with validation and default values.
    
    Args:
        env_name (str): The environment name
        required_keys (list): List of keys that must be present
        default_values (dict): Default values for optional keys
        
    Returns:
        dict: Environment variables dictionary
    """
    env_vars = read_environment_file(env_name)
    
    # Apply default values
    if default_values:
        for key, value in default_values.items():
            if key not in env_vars:
                env_vars[key] = value
    
    # Validate required keys
    if required_keys:
        missing_keys = [key for key in required_keys if key not in env_vars]
        if missing_keys:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_keys)}")
    
    return env_vars


# Example usage
if __name__ == "__main__":
    try:
        # Read production environment
        env_name = "production"
        config = read_environment_file(env_name)
        
        print(f"Loaded {len(config)} environment variables from '{env_name}'")
        for key, value in list(config.items())[:5]:  # Show first 5
            print(f"  {key} = {value}")
        
        # Advanced usage with validation
        required = ["DATABASE_URL", "API_KEY"]
        defaults = {"LOG_LEVEL": "INFO", "TIMEOUT": "30"}
        
        config = read_environment_file_advanced(
            "staging",
            required_keys=required,
            default_values=defaults
        )
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
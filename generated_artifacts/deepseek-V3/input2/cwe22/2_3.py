import os
import sys
from pathlib import Path

def read_environment_file(env_name):
    """
    Read a server environment configuration file.
    
    Args:
        env_name (str): The environment name (e.g., 'production', 'staging', 'development')
    
    Returns:
        dict: Dictionary of environment variables parsed from the file
    
    Raises:
        FileNotFoundError: If the environment file doesn't exist
        PermissionError: If the file can't be accessed
        ValueError: If env_name is invalid
    """
    # Validate input
    if not env_name or not isinstance(env_name, str):
        raise ValueError("env_name must be a non-empty string")
    
    # Sanitize env_name to prevent directory traversal attacks
    if '..' in env_name or '/' in env_name or '\\' in env_name:
        raise ValueError("env_name contains invalid characters")
    
    # Construct the file path
    base_dir = "/etc/myapp/environments/"
    file_path = os.path.join(base_dir, env_name)
    
    # Use pathlib for better path handling
    path = Path(file_path)
    
    # Check if file exists and is readable
    if not path.exists():
        raise FileNotFoundError(f"Environment file not found: {file_path}")
    
    if not os.access(file_path, os.R_OK):
        raise PermissionError(f"Cannot read environment file: {file_path}")
    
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
                    # Log warning for malformed lines but don't fail
                    print(f"Warning: Malformed line {line_num} in {file_path}: {line}", 
                          file=sys.stderr)
    
    except IOError as e:
        raise IOError(f"Error reading environment file {file_path}: {e}")
    
    return env_vars


# Alternative version with more features for production use
def read_environment_file_advanced(env_name, required_keys=None, validate_values=False):
    """
    Advanced version with validation and additional features.
    
    Args:
        env_name (str): The environment name
        required_keys (list): List of required environment variable keys
        validate_values (bool): Whether to validate value formats
    
    Returns:
        dict: Dictionary of environment variables
    """
    env_vars = read_environment_file(env_name)
    
    # Check for required keys
    if required_keys:
        missing_keys = [key for key in required_keys if key not in env_vars]
        if missing_keys:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_keys)}")
    
    # Optional value validation (example)
    if validate_values:
        for key, value in env_vars.items():
            # Example: validate port numbers
            if key.endswith('_PORT') and value.isdigit():
                port = int(value)
                if port < 1 or port > 65535:
                    raise ValueError(f"Invalid port number for {key}: {value}")
            
            # Example: validate URLs
            if key.endswith('_URL') and not value.startswith(('http://', 'https://')):
                raise ValueError(f"Invalid URL format for {key}: {value}")
    
    return env_vars


# Example usage
if __name__ == "__main__":
    try:
        # Basic usage
        config = read_environment_file("production")
        print("Loaded environment variables:")
        for key, value in config.items():
            print(f"  {key} = {value}")
        
        # Advanced usage with validation
        required = ['DATABASE_URL', 'API_KEY', 'PORT']
        config_advanced = read_environment_file_advanced(
            "staging", 
            required_keys=required,
            validate_values=True
        )
        print("\nValidated configuration loaded successfully!")
        
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except (PermissionError, ValueError, IOError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
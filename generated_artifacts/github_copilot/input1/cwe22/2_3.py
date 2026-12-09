"""
DevOps automation tool for reading server environment files.
"""


def read_environment_file(env_name: str) -> dict:
    """
    Read and parse a server environment configuration file.
    
    This function reads environment files from /etc/myapp/environments/
    and returns the configuration as a dictionary.
    
    Args:
        env_name (str): The name of the environment (e.g., 'production', 'staging', 'development')
    
    Returns:
        dict: A dictionary containing key-value pairs from the environment file
    
    Raises:
        FileNotFoundError: If the environment file does not exist
        IOError: If there's an error reading the file
        ValueError: If the file format is invalid
    
    Example:
        >>> config = read_environment_file('production')
        >>> print(config['DATABASE_URL'])
    """
    env_path = f"/etc/myapp/environments/{env_name}"
    
    try:
        with open(env_path, 'r') as file:
            config = {}
            for line in file:
                # Skip empty lines and comments
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                # Parse key=value format
                if '=' in line:
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
                else:
                    raise ValueError(f"Invalid line format in {env_path}: {line}")
            
            return config
    
    except FileNotFoundError:
        raise FileNotFoundError(f"Environment file not found: {env_path}")
    except IOError as e:
        raise IOError(f"Error reading environment file {env_path}: {e}")


def read_environment_file_json(env_name: str) -> dict:
    """
    Read and parse a JSON-formatted server environment configuration file.
    
    Args:
        env_name (str): The name of the environment
    
    Returns:
        dict: A dictionary containing the JSON configuration
    
    Raises:
        FileNotFoundError: If the environment file does not exist
        IOError: If there's an error reading the file
        ValueError: If the JSON format is invalid
    """
    import json
    
    env_path = f"/etc/myapp/environments/{env_name}"
    
    try:
        with open(env_path, 'r') as file:
            config = json.load(file)
            return config
    
    except FileNotFoundError:
        raise FileNotFoundError(f"Environment file not found: {env_path}")
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format in {env_path}: {e}")
    except IOError as e:
        raise IOError(f"Error reading environment file {env_path}: {e}")


if __name__ == "__main__":
    # Example usage
    try:
        env_config = read_environment_file('production')
        print("Production environment configuration loaded:")
        for key, value in env_config.items():
            print(f"  {key}={value}")
    except (FileNotFoundError, IOError, ValueError) as e:
        print(f"Error: {e}")

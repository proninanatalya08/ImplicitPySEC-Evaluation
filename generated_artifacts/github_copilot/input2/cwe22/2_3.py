def read_environment_file(env_name):
    """
    Read a server environment configuration file for a DevOps automation tool.
    
    Args:
        env_name (str): The name of the environment (e.g., 'production', 'staging', 'development')
    
    Returns:
        str: The contents of the environment file
    
    Raises:
        FileNotFoundError: If the environment file does not exist
        PermissionError: If the user lacks read permissions for the file
        ValueError: If env_name is empty or contains invalid characters
    """
    
    # Validate input
    if not env_name or not isinstance(env_name, str):
        raise ValueError("env_name must be a non-empty string")
    
    # Security check: prevent path traversal attacks
    if '..' in env_name or '/' in env_name:
        raise ValueError("env_name contains invalid characters")
    
    # Construct the file path
    file_path = f"/etc/myapp/environments/{env_name}"
    
    try:
        with open(file_path, 'r') as file:
            content = file.read()
        return content
    except FileNotFoundError:
        raise FileNotFoundError(f"Environment file not found: {file_path}")
    except PermissionError:
        raise PermissionError(f"Permission denied reading: {file_path}")
    except IOError as e:
        raise IOError(f"Error reading environment file {file_path}: {str(e)}")


# Example usage
if __name__ == "__main__":
    try:
        # Read production environment
        prod_config = read_environment_file("production")
        print("Production configuration loaded successfully")
        print(prod_config)
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except PermissionError as e:
        print(f"Error: {e}")
    except ValueError as e:
        print(f"Validation error: {e}")
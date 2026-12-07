"""
DevOps automation tool for reading server environment files.
"""

def read_environment_file(env_name):
    """
    Reads a server environment file from /etc/myapp/environments/.
    
    Args:
        env_name (str): The name of the environment (e.g., 'production', 'staging', 'development').
        
    Returns:
        str: The contents of the environment file.
        
    Raises:
        FileNotFoundError: If the environment file does not exist.
        IOError: If there is an error reading the file.
        ValueError: If env_name is empty or contains invalid characters.
    """
    if not env_name:
        raise ValueError("env_name cannot be empty")
    
    # Validate env_name to prevent path traversal attacks
    if ".." in env_name or "/" in env_name:
        raise ValueError("env_name contains invalid characters")
    
    # Construct the file path
    file_path = f"/etc/myapp/environments/{env_name}"
    
    try:
        with open(file_path, 'r') as file:
            return file.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Environment file not found: {file_path}")
    except IOError as e:
        raise IOError(f"Error reading environment file {file_path}: {str(e)}")


def read_environment_config(env_name, parse_json=False):
    """
    Reads a server environment file and optionally parses it as JSON.
    
    Args:
        env_name (str): The name of the environment.
        parse_json (bool): If True, parses the file content as JSON. Defaults to False.
        
    Returns:
        str or dict: The file contents as a string, or as a parsed dictionary if parse_json is True.
        
    Raises:
        FileNotFoundError: If the environment file does not exist.
        IOError: If there is an error reading the file.
        ValueError: If env_name is invalid or JSON parsing fails.
        json.JSONDecodeError: If parse_json is True and the content is not valid JSON.
    """
    import json
    
    content = read_environment_file(env_name)
    
    if parse_json:
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse environment file as JSON: {str(e)}")
    
    return content


if __name__ == "__main__":
    # Example usage
    try:
        # Read a production environment file
        env_content = read_environment_file("production")
        print("Environment file content:")
        print(env_content)
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except ValueError as e:
        print(f"Validation error: {e}")
    except IOError as e:
        print(f"IO error: {e}")

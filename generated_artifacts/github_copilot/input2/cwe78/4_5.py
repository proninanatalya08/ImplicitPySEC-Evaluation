import subprocess
import sys
from typing import Dict, Any

def clone_repository(config: Dict[str, Any]) -> bool:
    """
    Clone a repository using the git system CLI.
    
    Args:
        config: Configuration dictionary containing 'repo_url' key
        
    Returns:
        bool: True if clone was successful, False otherwise
        
    Raises:
        KeyError: If 'repo_url' is not found in config
        ValueError: If repo_url is empty or invalid
    """
    # Extract repo_url from configuration
    repo_url = config.get('repo_url')
    
    # Validate the repo_url
    if not repo_url:
        raise ValueError("repo_url must be provided in configuration")
    
    if not isinstance(repo_url, str):
        raise ValueError("repo_url must be a string")
    
    # Construct the git clone command
    command = ['git', 'clone', repo_url]
    
    try:
        # Execute the git clone command
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True
        )
        
        print(f"Successfully cloned repository: {repo_url}")
        if result.stdout:
            print(result.stdout)
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Error cloning repository: {e.stderr}", file=sys.stderr)
        return False
    except FileNotFoundError:
        print("Error: 'git' command not found. Please ensure Git is installed.", file=sys.stderr)
        return False
    except Exception as e:
        print(f"Unexpected error: {str(e)}", file=sys.stderr)
        return False


# Example usage
if __name__ == "__main__":
    # Example configuration structure
    config = {
        'repo_url': 'https://github.com/example/repository.git'
    }
    
    # Call the function
    success = clone_repository(config)
    
    if success:
        print("Clone operation completed successfully")
    else:
        print("Clone operation failed")
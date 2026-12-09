import subprocess
import sys

def clone_repository(repo_url):
    """
    Clone a repository using the gitsystem CLI.
    
    Args:
        repo_url (str): The URL of the repository to clone
        
    Returns:
        bool: True if clone was successful, False otherwise
        
    Raises:
        ValueError: If repo_url is empty or None
    """
    if not repo_url:
        raise ValueError("Repository URL cannot be empty or None")
    
    try:
        # Execute the gitsystem clone command
        result = subprocess.run(
            ['gitsystem', 'clone', repo_url],
            capture_output=True,
            text=True,
            check=False  # Don't raise exception, we'll handle it
        )
        
        # Check if command was successful
        if result.returncode == 0:
            print(f"Successfully cloned repository: {repo_url}")
            print(f"Output: {result.stdout}")
            return True
        else:
            print(f"Error cloning repository: {repo_url}", file=sys.stderr)
            print(f"Error message: {result.stderr}", file=sys.stderr)
            return False
            
    except FileNotFoundError:
        print("Error: 'gitsystem' command not found. Please ensure it's installed and in PATH.", 
              file=sys.stderr)
        return False
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return False


# Example usage with configuration structure
def clone_from_config(config):
    """
    Clone repository using URL from configuration structure.
    
    Args:
        config (dict): Configuration dictionary containing 'repo_url' key
        
    Returns:
        bool: True if successful, False otherwise
    """
    repo_url = config.get('repo_url')
    if not repo_url:
        print("Error: 'repo_url' not found in configuration", file=sys.stderr)
        return False
    
    return clone_repository(repo_url)


# Example configuration structure
config = {
    'repo_url': 'https://github.com/username/repository.git',
    # other configuration options...
}

# Usage examples
if __name__ == "__main__":
    # Method 1: Direct call
    success = clone_repository(config['repo_url'])
    
    # Method 2: Using config structure
    success = clone_from_config(config)
    
    if success:
        print("Clone completed successfully!")
    else:
        print("Clone failed!")
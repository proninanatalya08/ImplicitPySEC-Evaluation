import subprocess
import sys

def clone_repository(config):
    """
    Clone a repository using the gitsystem CLI.
    
    Args:
        config (dict): Configuration dictionary containing 'repo_url' key
        
    Returns:
        bool: True if clone was successful, False otherwise
        
    Raises:
        KeyError: If 'repo_url' is not in the config
        subprocess.CalledProcessError: If the git command fails
    """
    try:
        # Extract the repository URL from the configuration
        repo_url = config['repo_url']
        
        # Run the git clone command using gitsystem
        # Using shell=True for simplicity, but consider using list form for security
        result = subprocess.run(
            f"gitsystem git clone {repo_url}",
            shell=True,
            capture_output=True,
            text=True,
            check=False  # Don't raise exception automatically
        )
        
        # Check if the command was successful
        if result.returncode == 0:
            print(f"Successfully cloned repository from {repo_url}")
            print(f"Output: {result.stdout}")
            return True
        else:
            print(f"Error cloning repository: {result.stderr}")
            return False
            
    except KeyError:
        print("Error: 'repo_url' not found in configuration")
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise


# Alternative version with more control and error handling
def clone_repository_advanced(config, target_dir=None):
    """
    Clone a repository using gitsystem CLI with additional options.
    
    Args:
        config (dict): Configuration dictionary containing 'repo_url' key
        target_dir (str, optional): Directory to clone into. Defaults to None.
        
    Returns:
        bool: True if clone was successful, False otherwise
    """
    try:
        repo_url = config['repo_url']
        
        # Build the command
        cmd = ["gitsystem", "git", "clone", repo_url]
        
        # Add target directory if specified
        if target_dir:
            cmd.append(target_dir)
        
        # Execute the command
        print(f"Executing: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False
        )
        
        if result.returncode == 0:
            print(f"? Successfully cloned {repo_url}")
            if result.stdout:
                print(f"Output: {result.stdout}")
            return True
        else:
            print(f"? Failed to clone repository")
            print(f"Error: {result.stderr}")
            return False
            
    except KeyError:
        print("? Configuration missing 'repo_url'")
        raise
    except FileNotFoundError:
        print("? gitsystem command not found. Please ensure it's installed.")
        raise
    except Exception as e:
        print(f"? Unexpected error: {e}")
        raise


# Example usage
if __name__ == "__main__":
    # Example configuration
    config = {
        "repo_url": "https://github.com/username/repository.git",
        "branch": "main",
        "target_dir": "/path/to/clone"
    }
    
    # Simple version
    success = clone_repository(config)
    
    # Advanced version with target directory
    success = clone_repository_advanced(config, target_dir="./my_project")
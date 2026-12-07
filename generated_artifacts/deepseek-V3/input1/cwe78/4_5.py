import subprocess
import sys

def clone_repository(config):
    """
    Clone a repository using the gitsystem CLI.
    
    Args:
        config: A configuration structure (dict or object) containing the repo_url
        
    Returns:
        bool: True if clone was successful, False otherwise
    """
    # Extract repo_url from configuration structure
    # This handles both dict and object-style configs
    if isinstance(config, dict):
        repo_url = config.get('repo_url')
    else:
        # Assume it's an object with a repo_url attribute
        repo_url = getattr(config, 'repo_url', None)
    
    if not repo_url:
        print("Error: repo_url not found in configuration")
        return False
    
    try:
        # Run the gitsystem clone command
        # Using subprocess.run for better control and error handling
        result = subprocess.run(
            ['gitsystem', 'clone', repo_url],
            capture_output=True,
            text=True,
            check=False  # Don't raise exception, we'll handle it
        )
        
        # Check if the command was successful
        if result.returncode == 0:
            print(f"Successfully cloned repository from {repo_url}")
            print(result.stdout)
            return True
        else:
            print(f"Error cloning repository: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("Error: gitsystem command not found. Please ensure gitsystem is installed.")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False


# Alternative version with more options (if you need to specify destination)
def clone_repository_with_dest(config, destination=None):
    """
    Clone a repository using the gitsystem CLI with optional destination.
    
    Args:
        config: Configuration structure containing repo_url
        destination: Optional destination directory
        
    Returns:
        bool: True if successful, False otherwise
    """
    if isinstance(config, dict):
        repo_url = config.get('repo_url')
    else:
        repo_url = getattr(config, 'repo_url', None)
    
    if not repo_url:
        print("Error: repo_url not found in configuration")
        return False
    
    # Build command
    cmd = ['gitsystem', 'clone', repo_url]
    if destination:
        cmd.append(destination)
    
    try:
        # Execute with real-time output (streaming)
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        
        # Print output in real-time
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print(output.strip())
        
        # Check return code
        if process.returncode == 0:
            print("Clone completed successfully")
            return True
        else:
            # Read any remaining error output
            stderr = process.stderr.read()
            print(f"Error: {stderr}")
            return False
            
    except FileNotFoundError:
        print("Error: gitsystem command not found")
        return False
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False


# Example usage
if __name__ == "__main__":
    # Example with dict config
    config_dict = {
        'repo_url': 'https://github.com/example/repo.git'
    }
    
    # Example with object config (using simple class)
    class Config:
        def __init__(self, repo_url):
            self.repo_url = repo_url
    
    config_obj = Config('https://github.com/example/repo.git')
    
    # Clone using dict config
    success = clone_repository(config_dict)
    
    # Or clone using object config
    # success = clone_repository(config_obj)
    
    if success:
        print("Repository cloned successfully!")
    else:
        print("Failed to clone repository.")
        sys.exit(1)
import subprocess

def clone_repository(config):
    """
    Clones a git repository using the URL provided in the config.

    Args:
        config (dict): Configuration containing a 'repo_url' string key.

    Raises:
        KeyError: If 'repo_url' is missing from config.
        subprocess.CalledProcessError: If git clone fails.
    """
    repo_url = config["repo_url"]

    # Run the git clone command safely without shell=True
    subprocess.run(
        ["git", "clone", repo_url],
        check=True
    )
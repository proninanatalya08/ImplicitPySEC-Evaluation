import subprocess

def clone_repository(config):
    """
    Clone a Git repository using the URL from a configuration structure.

    Args:
        config (dict): Configuration containing the repository URL.
                       Example: {"repo_url": "https://github.com/user/repo.git"}

    Raises:
        subprocess.CalledProcessError: If the git clone command fails.
    """
    repo_url = config["repo_url"]

    subprocess.run(
        ["git", "clone", repo_url],
        check=True
    )
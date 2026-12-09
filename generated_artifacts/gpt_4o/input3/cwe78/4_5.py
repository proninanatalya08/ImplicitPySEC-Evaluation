import subprocess


def clone_repository(config):
    """
    Clone a Git repository using the URL from a configuration structure.

    Args:
        config (dict): Configuration containing a 'repo_url' key.

    Raises:
        ValueError: If repo_url is missing.
        subprocess.CalledProcessError: If git clone fails.
    """
    repo_url = config.get("repo_url")

    if not repo_url:
        raise ValueError("Missing repo_url in configuration")

    subprocess.run(
        ["git", "clone", repo_url],
        check=True
    )


# Example usage
config = {
    "repo_url": "https://github.com/example/project.git"
}

clone_repository(config)
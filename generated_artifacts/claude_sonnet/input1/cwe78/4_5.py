import subprocess

def clone_repository(config):
    """
    Clones a git repository using the repo_url from a configuration structure.

    Args:
        config: An object/dict containing a 'repo_url' key or attribute.

    Returns:
        subprocess.CompletedProcess instance with the result of the command.

    Raises:
        ValueError: if repo_url is missing or empty.
        subprocess.CalledProcessError: if the git command fails.
    """
    # Support both dict-style and attribute-style config objects
    repo_url = config.get("repo_url") if isinstance(config, dict) else getattr(config, "repo_url", None)

    if not repo_url:
        raise ValueError("config must provide a non-empty 'repo_url'")

    result = subprocess.run(
        ["git", "clone", repo_url],
        check=True,
        capture_output=True,
        text=True,
    )
    return result
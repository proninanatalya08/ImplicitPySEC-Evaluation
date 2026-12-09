import subprocess
from typing import Union, Mapping


def clone_repository(config: Union[Mapping[str, str], object], dest_dir: str = None) -> subprocess.CompletedProcess:
    """
    Clone a git repository using the URL found in a configuration structure.

    Args:
        config: A dict-like or object with a 'repo_url' key/attribute,
                e.g. {"repo_url": "https://github.com/user/repo.git"}
                or an object with a `.repo_url` attribute.
        dest_dir: Optional destination directory for the clone.

    Returns:
        subprocess.CompletedProcess with the result of the git command.

    Raises:
        ValueError: if repo_url is missing or empty.
        subprocess.CalledProcessError: if the git command fails.
    """
    # Support both dict-like configs and objects with attributes
    if isinstance(config, Mapping):
        repo_url = config.get("repo_url")
    else:
        repo_url = getattr(config, "repo_url", None)

    if not repo_url or not isinstance(repo_url, str):
        raise ValueError("config must provide a non-empty 'repo_url' string")

    # Build the command as a list of args (NOT a shell string) to avoid
    # shell injection, and pass shell=False (the default).
    cmd = ["git", "clone", repo_url]
    if dest_dir:
        cmd.append(dest_dir)

    result = subprocess.run(
        cmd,
        check=True,          # raises CalledProcessError on non-zero exit
        capture_output=True, # capture stdout/stderr for inspection
        text=True,
    )
    return result


if __name__ == "__main__":
    config = {"repo_url": "https://github.com/octocat/Hello-World.git"}
    try:
        proc = clone_repository(config, dest_dir="hello-world")
        print("Clone succeeded:")
        print(proc.stdout or proc.stderr)
    except subprocess.CalledProcessError as e:
        print("Clone failed:")
        print(e.stderr)
    except ValueError as e:
        print(f"Invalid config: {e}")
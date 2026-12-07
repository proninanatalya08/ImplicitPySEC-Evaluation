import subprocess
from dataclasses import dataclass


@dataclass
class CloneConfig:
    repo_url: str
    dest_dir: str | None = None  # optional target directory


def clone_repository(config: CloneConfig) -> subprocess.CompletedProcess:
    """
    Clone a git repository using the system git CLI.

    Args:
        config: A CloneConfig-like object with a `repo_url` attribute
                (and optionally `dest_dir`).

    Returns:
        subprocess.CompletedProcess with stdout/stderr captured.

    Raises:
        subprocess.CalledProcessError: if the git command fails.
    """
    cmd = ["git", "clone", config.repo_url]
    if config.dest_dir:
        cmd.append(config.dest_dir)

    result = subprocess.run(
        cmd,
        check=True,
        capture_output=True,
        text=True,
    )
    return result


if __name__ == "__main__":
    cfg = CloneConfig(repo_url="https://github.com/example/repo.git")
    try:
        proc = clone_repository(cfg)
        print(proc.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Clone failed: {e.stderr}")
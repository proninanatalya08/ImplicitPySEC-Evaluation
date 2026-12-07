import shutil
import subprocess
from typing import Dict, Optional

def clone_repo(config: Dict[str, str], dest: Optional[str] = None) -> subprocess.CompletedProcess:
    """
    Clone a repository using the system 'git' CLI.

    - Expects the repo URL to be in config['arepo_urlstring'].
    - Optionally accepts a destination directory name in `dest`.
    - Raises ValueError if the config key is missing.
    - Raises EnvironmentError if 'git' is not available on PATH.
    - Raises RuntimeError if 'git clone' fails.
    - Returns subprocess.CompletedProcess on success (contains stdout/stderr).
    """
    repo_url = config.get("arepo_urlstring")
    if not repo_url:
        raise ValueError("Configuration must include 'arepo_urlstring' with the repository URL.")

    if shutil.which("git") is None:
        raise EnvironmentError("'git' executable not found on PATH.")

    cmd = ["git", "clone", repo_url]
    if dest:
        cmd.append(dest)

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        return result
    except subprocess.CalledProcessError as e:
        # Provide useful error text while preserving the original exception
        stderr = e.stderr or e.stdout or str(e)
        raise RuntimeError(f"'git clone' failed: {stderr.strip()}") from e
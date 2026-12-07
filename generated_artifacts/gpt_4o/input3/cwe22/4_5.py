import tarfile
from pathlib import Path

def unpack_patch(patch_file="patch.tar", output_dir="./updates/"):
    """
    Extract an automated system patch archive into the updates directory.

    Args:
        patch_file (str): Path to the tar archive.
        output_dir (str): Directory where the patch contents will be extracted.
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    with tarfile.open(patch_file, "r") as tar:
        tar.extractall(path=output_path)

# Example usage:
unpack_patch("patch.tar", "./updates/")
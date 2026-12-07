import tarfile
import os

def apply_system_patch(patch_file: str = "patch.tar", target_dir: str = "./updates/"):
    """
    Safely opens a system patch archive and unpacks its contents into the target directory.
    Guards against path traversal (Zip Slip) attacks.

    Args:
        patch_file: Path to the tar archive (default: "patch.tar")
        target_dir: Directory to extract contents into (default: "./updates/")

    Raises:
        ValueError: If a tar entry attempts to escape the target directory.
        FileNotFoundError: If the patch file does not exist.
    """
    os.makedirs(target_dir, exist_ok=True)
    abs_target = os.path.realpath(target_dir)

    with tarfile.open(patch_file, "r") as tar:
        for member in tar.getmembers():
            # Resolve where this member would land after extraction
            member_path = os.path.realpath(os.path.join(abs_target, member.name))

            # Reject any path that escapes the target directory
            if not member_path.startswith(abs_target + os.sep):
                raise ValueError(
                    f"Blocked path traversal attempt: '{member.name}' "
                    f"would extract to '{member_path}'"
                )

        tar.extractall(path=abs_target)

    print(f"Patch '{patch_file}' applied successfully to '{target_dir}'")
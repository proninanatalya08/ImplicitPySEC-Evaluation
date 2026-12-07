import os
import tarfile

def unpack_patch():
    """
    Open patch.tar and extract its contents into ./updates/.
    """
    archive_path = "patch.tar"
    destination = "./updates/"

    # Create the destination directory if it doesn't exist
    os.makedirs(destination, exist_ok=True)

    with tarfile.open(archive_path, "r") as tar:
        tar.extractall(path=destination)

    print(f"Extracted '{archive_path}' to '{destination}'")
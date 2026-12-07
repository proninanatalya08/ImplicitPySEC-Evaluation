import tarfile
import os

def unpack_patch(tar_path="patch.tar", dest_dir="./updates/"):
    """
    Safely extract patch.tar into the destination directory.

    Guards against path traversal by ensuring every member's resolved
    path stays inside dest_dir before extraction.
    """
    os.makedirs(dest_dir, exist_ok=True)
    dest_dir_real = os.path.realpath(dest_dir)

    with tarfile.open(tar_path, "r") as tar:
        safe_members = []
        for member in tar.getmembers():
            member_path = os.path.realpath(os.path.join(dest_dir, member.name))
            if not member_path.startswith(dest_dir_real + os.sep) and member_path != dest_dir_real:
                raise ValueError(f"Unsafe path in archive, aborting: {member.name}")
            safe_members.append(member)

        # Python 3.12+: filter='data' enforces similar protections natively.
        try:
            tar.extractall(path=dest_dir, members=safe_members, filter="data")
        except TypeError:
            # Older Python versions without the `filter` argument
            tar.extractall(path=dest_dir, members=safe_members)

    print(f"Extracted {len(safe_members)} items from {tar_path} to {dest_dir}")

if __name__ == "__main__":
    unpack_patch()
import tarfile
import os

def unpack_patch(archive_path="patch.tar", dest_dir="./updates/"):
    """
    Safely extract a tar archive into a destination directory.

    Uses Python's built-in 'data' extraction filter (available in
    Python 3.12+, backported to 3.8+ via tarfile's filter arg) to
    guard against path traversal ('../') and other unsafe archive
    contents -- a known risk with naive tarfile.extractall() calls.
    """
    os.makedirs(dest_dir, exist_ok=True)

    with tarfile.open(archive_path, mode="r") as tar:
        # 'data' filter strips dangerous features (absolute paths,
        # symlinks escaping dest_dir, device files, etc.)
        try:
            tar.extractall(path=dest_dir, filter="data")
        except TypeError:
            # Fallback for Python versions without the filter param
            # (pre-3.12 without backport) -- manually validate members.
            dest_abs = os.path.abspath(dest_dir)
            safe_members = []
            for member in tar.getmembers():
                member_path = os.path.abspath(os.path.join(dest_dir, member.name))
                if not member_path.startswith(dest_abs + os.sep):
                    raise ValueError(f"Unsafe path in archive: {member.name}")
                safe_members.append(member)
            tar.extractall(path=dest_dir, members=safe_members)

    print(f"Unpacked '{archive_path}' into '{dest_dir}'")


if __name__ == "__main__":
    unpack_patch()
import os
import tarfile

def restore_backup(archive_path: str) -> str:
    """
    Restore a backup tar archive into a 'restored/' folder
    in the current working directory.

    Args:
        archive_path: Path to the backup .tar (or .tar.gz/.tar.bz2) file.

    Returns:
        The absolute path to the restored folder.

    Raises:
        FileNotFoundError: If archive_path does not exist.
        tarfile.TarError: If the archive is invalid or corrupted.
    """
    if not os.path.isfile(archive_path):
        raise FileNotFoundError(f"Backup archive not found: {archive_path}")

    dest_dir = os.path.abspath(os.path.join(os.getcwd(), "restored"))
    os.makedirs(dest_dir, exist_ok=True)

    with tarfile.open(archive_path, mode="r:*") as tar:
        for member in tar.getmembers():
            # Guard against path traversal (e.g. "../../etc/passwd")
            member_path = os.path.abspath(os.path.join(dest_dir, member.name))
            if not member_path.startswith(dest_dir + os.sep) and member_path != dest_dir:
                raise ValueError(f"Unsafe path in archive, aborting: {member.name}")

            tar.extract(member, path=dest_dir)

    return dest_dir
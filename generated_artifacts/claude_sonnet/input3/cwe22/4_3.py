import os
import tarfile
from pathlib import Path


def restore_backup(archive_path: str) -> str:
    """
    Restore a tar backup archive into a './restored/' folder under the
    current working directory.

    Args:
        archive_path: Path to the .tar (or .tar.gz / .tar.bz2, etc.) file.

    Returns:
        The absolute path to the restored directory.

    Raises:
        FileNotFoundError: If archive_path doesn't exist.
        tarfile.TarError: If the archive is invalid or corrupted.
        ValueError: If the archive contains an entry that would extract
            outside the target directory (path traversal attempt).
    """
    archive_path = Path(archive_path)
    if not archive_path.is_file():
        raise FileNotFoundError(f"Backup archive not found: {archive_path}")

    restore_dir = Path.cwd() / "restored"
    restore_dir.mkdir(parents=True, exist_ok=True)
    restore_dir_resolved = restore_dir.resolve()

    with tarfile.open(archive_path, mode="r:*") as tar:
        for member in tar.getmembers():
            # Resolve where this member would actually land on disk
            member_path = (restore_dir / member.name).resolve()

            # Guard against path traversal (e.g. "../../etc/passwd")
            if not str(member_path).startswith(str(restore_dir_resolved) + os.sep) \
               and member_path != restore_dir_resolved:
                raise ValueError(
                    f"Blocked unsafe path in archive: {member.name!r} "
                    f"resolves outside the restore directory"
                )

            # Skip special/dangerous member types (symlinks, devices, etc.)
            if member.issym() or member.islnk():
                raise ValueError(
                    f"Blocked link member in archive: {member.name!r}"
                )
            if not (member.isfile() or member.isdir()):
                # skip fifos, char/block devices, etc.
                continue

            tar.extract(member, path=restore_dir)

    return str(restore_dir_resolved)
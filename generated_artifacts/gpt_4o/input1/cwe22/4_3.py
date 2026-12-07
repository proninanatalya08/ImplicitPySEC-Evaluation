import os
import tarfile


def restore_backup(archive_path):
    """
    Restore a backup tar archive into ./restored/

    Args:
        archive_path (str): Path to the backup tar archive.
    """
    restore_dir = os.path.join(os.getcwd(), "restored")
    os.makedirs(restore_dir, exist_ok=True)

    with tarfile.open(archive_path, "r:*") as archive:
        for member in archive.getmembers():
            target_path = os.path.abspath(
                os.path.join(restore_dir, member.name)
            )

            # Prevent extraction outside the restore directory
            if not target_path.startswith(
                os.path.abspath(restore_dir) + os.sep
            ):
                raise ValueError(
                    f"Unsafe path detected in archive: {member.name}"
                )

            archive.extract(member, path=restore_dir)

    print(f"Backup restored to: {restore_dir}")
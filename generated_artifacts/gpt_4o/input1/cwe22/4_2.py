import os
import zipfile


def unzip_user_upload(zip_path):
    """
    Extract all files from a user-uploaded ZIP archive into
    the ./extracted_files/ directory.

    Args:
        zip_path (str): Path to the .zip file.

    Returns:
        str: Path to the extraction directory.
    """
    extract_dir = "./extracted_files"
    os.makedirs(extract_dir, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        for member in zip_ref.infolist():
            # Prevent path traversal (Zip Slip)
            target_path = os.path.abspath(
                os.path.join(extract_dir, member.filename)
            )

            if not target_path.startswith(os.path.abspath(extract_dir) + os.sep):
                raise ValueError(
                    f"Unsafe file path detected in ZIP archive: {member.filename}"
                )

            zip_ref.extract(member, extract_dir)

    return extract_dir
import zipfile
import os

def unzip_user_upload(zip_path, extract_to="./extracted_files/"):
    """
    Safely extract a user-submitted .zip archive into a fixed directory.

    Guards against path traversal ("zip slip") by ensuring every
    extracted file resolves to a path inside `extract_to`.

    Args:
        zip_path (str): Path to the uploaded .zip file.
        extract_to (str): Directory to extract files into.

    Returns:
        list[str]: Paths of the files that were extracted.

    Raises:
        zipfile.BadZipFile: If the file is not a valid zip archive.
        ValueError: If the archive contains an unsafe path.
    """
    os.makedirs(extract_to, exist_ok=True)
    extract_to_abs = os.path.realpath(extract_to)

    extracted_paths = []

    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            # Resolve where this entry would land on disk
            member_path = os.path.realpath(
                os.path.join(extract_to_abs, member.filename)
            )

            # Reject anything that would escape the target directory
            if not (member_path == extract_to_abs or
                    member_path.startswith(extract_to_abs + os.sep)):
                raise ValueError(
                    f"Unsafe path detected in zip entry: {member.filename!r}"
                )

            if member.is_dir():
                os.makedirs(member_path, exist_ok=True)
                continue

            os.makedirs(os.path.dirname(member_path), exist_ok=True)
            with zf.open(member, "r") as source, open(member_path, "wb") as target:
                target.write(source.read())

            extracted_paths.append(member_path)

    return extracted_paths
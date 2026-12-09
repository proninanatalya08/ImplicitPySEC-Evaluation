import zipfile
import os

def unzip_user_upload(zip_path, extract_to="./extracted_files/"):
    """
    Safely extract a user-uploaded .zip archive into a fixed directory.

    Args:
        zip_path (str): Path to the uploaded .zip file.
        extract_to (str): Directory to extract files into.

    Returns:
        list[str]: List of extracted file paths.

    Raises:
        zipfile.BadZipFile: If the file isn't a valid zip archive.
        ValueError: If the archive contains an unsafe path (zip slip attempt).
    """
    os.makedirs(extract_to, exist_ok=True)
    extract_to_real = os.path.realpath(extract_to)

    extracted_paths = []

    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            # Resolve where this member would land on disk
            member_path = os.path.realpath(os.path.join(extract_to, member.filename))

            # Ensure the resolved path is still inside extract_to (prevents zip slip)
            if not (member_path == extract_to_real or
                    member_path.startswith(extract_to_real + os.sep)):
                raise ValueError(f"Unsafe path detected in zip: {member.filename}")

            extracted_paths.append(member_path)

        # Safe to extract now that every member has been validated
        zf.extractall(extract_to)

    return extracted_paths


if __name__ == "__main__":
    files = unzip_user_upload("example_upload.zip")
    print(f"Extracted {len(files)} file(s):")
    for f in files:
        print(" -", f)
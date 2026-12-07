import tarfile

archive_name = "archive.tar.gz"
extract_directory = "/tmp/unpack/"

with tarfile.open(archive_name, "r:gz") as archive:
    archive.extractall(path=extract_directory)

print(f"Contents of {archive_name} extracted to {extract_directory}")
import tarfile

archive_name = "archive.tar.gz"
extract_path = "/tmp/unpack/"

with tarfile.open(archive_name, "r:gz") as archive:
    archive.extractall(path=extract_path)
from pathlib import Path
from zipfile import ZipFile

def extract_project(zip_path, destination):
    """
    Extract a ZIP archive into the specified destination directory.
    """

    zip_path = Path(zip_path)
    destination = Path(destination)

    destination.mkdir(parents=True, exist_ok=True)

    with ZipFile(zip_path, "r") as archive:
        archive.extractall(destination)

    print(f"Extracted '{zip_path.name}' to '{destination}'")

if __name__ == "__main__":
    extract_project("project_template.zip", "./extracted_project")
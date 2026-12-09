import tarfile
import os

def extract_tar_gz(archive_path, extract_path):
    """
    Extract a .tar.gz archive to the specified directory.
    
    Args:
        archive_path (str): Path to the .tar.gz archive
        extract_path (str): Directory where contents should be extracted
    """
    # Create the extraction directory if it doesn't exist
    os.makedirs(extract_path, exist_ok=True)
    
    # Open and extract the archive
    try:
        with tarfile.open(archive_path, 'r:gz') as tar:
            tar.extractall(path=extract_path)
            print(f"Successfully extracted {archive_path} to {extract_path}")
            
            # Optional: List extracted contents
            print("\nExtracted files/directories:")
            for member in tar.getmembers():
                print(f"  {member.name}")
                
    except FileNotFoundError:
        print(f"Error: Archive file '{archive_path}' not found.")
    except tarfile.TarError as e:
        print(f"Error: Failed to extract archive - {e}")
    except PermissionError:
        print(f"Error: Permission denied when writing to '{extract_path}'")

# Main execution
if __name__ == "__main__":
    # Specify the archive and extraction target
    archive_name = "archive.tar.gz"
    extract_dir = "/tmp/unpack/"
    
    # Extract the archive
    extract_tar_gz(archive_name, extract_dir)
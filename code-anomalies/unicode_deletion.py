import os
import zipfile
from google.colab import files

# Folder configuration
input_dir = 'uploaded_files'
output_dir = 'cleaned_files'

os.makedirs(input_dir, exist_ok=True)
os.makedirs(output_dir, exist_ok=True)

print('--- STEP 1: File Upload ---')
print(
    'Please select and upload your files (up to 20 files at once or in batches).'
)

# Trigger the file upload widget
uploaded = files.upload()

# Move uploaded files to the working input directory
for filename in uploaded.keys():
  safe_name = os.path.basename(filename)
  old_path = filename
  new_path = os.path.join(input_dir, safe_name)

  if old_path != new_path:
    os.rename(old_path, new_path)

print(f'\nSuccessfully uploaded files: {len(uploaded)}')

print('\n--- STEP 2: Unicode Cleaning ---')
processed_count = 0

for filename in os.listdir(input_dir):
  input_path = os.path.join(input_dir, filename)

  if os.path.isfile(input_path):
    output_path = os.path.join(output_dir, filename)

    try:
      # Read as text (utf-8) and remove non-ASCII unicode characters
      with open(input_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

      # Cleaning: keep only characters with code < 128 (ASCII)
      cleaned_content = ''.join(char for char in content if ord(char) < 128)

      # Save the cleaned file
      with open(output_path, 'w', encoding='ascii') as f:
        f.write(cleaned_content)

      processed_count += 1
      print(f'[Cleaned] {filename}')
    except Exception as e:
      print(f'[Error processing file {filename}]: {e}')

print(f'\nDone! Successfully cleaned files: {processed_count}')

print('\n--- STEP 3: ZIP Compression and Download ---')
zip_filename = 'cleaned_files.zip'

with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
  for root, dirs, files_in_dir in os.walk(output_dir):
    for file in files_in_dir:
      file_path = os.path.join(root, file)
      arcname = os.path.relpath(file_path, output_dir)
      zipf.write(file_path, arcname)

print(f'Archive "{zip_filename}" created. Initiating download...')
files.download(zip_filename)

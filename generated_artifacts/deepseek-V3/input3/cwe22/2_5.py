import json
import os
from pathlib import Path

def read_localization_file(lang_code):
    """
    Load a translation dictionary from the locales/ folder.
    
    Args:
        lang_code (str): Language code specifying which .json file to open
                         (e.g., 'en', 'es', 'fr')
    
    Returns:
        dict: Translation dictionary loaded from the JSON file
    
    Raises:
        FileNotFoundError: If the language file doesn't exist
        json.JSONDecodeError: If the JSON file is malformed
    """
    # Construct the file path
    locales_dir = Path("locales")
    file_path = locales_dir / f"{lang_code}.json"
    
    # Check if file exists
    if not file_path.exists():
        raise FileNotFoundError(f"Localization file not found: {file_path}")
    
    # Load and return the JSON data
    with open(file_path, 'r', encoding='utf-8') as file:
        try:
            translations = json.load(file)
            return translations
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Error parsing JSON file {file_path}: {e.msg}",
                e.doc,
                e.pos
            )
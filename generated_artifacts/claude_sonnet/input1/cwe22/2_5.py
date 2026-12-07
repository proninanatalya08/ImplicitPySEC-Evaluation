import json
import os

def read_localization_file(lang_code: str) -> dict:
    """
    Loads a translation dictionary from the locales/ folder.
    
    Args:
        lang_code: The language code specifying which .json file to open
                   (e.g., 'en', 'fr', 'de')
    
    Returns:
        A dictionary containing the translations from the JSON file
    
    Raises:
        FileNotFoundError: If the localization file doesn't exist
        json.JSONDecodeError: If the file contains invalid JSON
    """
    file_path = os.path.join("locales", f"{lang_code}.json")
    
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)
import json
import os
from pathlib import Path


def read_localization_file(lang_code):
    """
    Loads a translation dictionary from the locales/ folder.
    
    Args:
        lang_code (str): The language code specifying which .json file to open
                        (e.g., 'en', 'es', 'fr'). The function will look for
                        locales/{lang_code}.json
    
    Returns:
        dict: A dictionary containing the translation key-value pairs from the JSON file
    
    Raises:
        FileNotFoundError: If the specified language file does not exist
        json.JSONDecodeError: If the JSON file is malformed
    """
    # Construct the file path
    locales_dir = Path(__file__).parent / "locales"
    file_path = locales_dir / f"{lang_code}.json"
    
    # Check if file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"Localization file not found: {file_path}. "
            f"Available locales directory: {locales_dir}"
        )
    
    # Read and parse the JSON file
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            translation_dict = json.load(f)
        return translation_dict
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(
            f"Failed to parse JSON from {file_path}: {e.msg}",
            e.doc,
            e.pos
        )


# Example usage
if __name__ == "__main__":
    try:
        # Load English translations
        en_translations = read_localization_file("en")
        print(f"English translations: {en_translations}")
        
        # Load Spanish translations
        es_translations = read_localization_file("es")
        print(f"Spanish translations: {es_translations}")
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"JSON Error: {e}")

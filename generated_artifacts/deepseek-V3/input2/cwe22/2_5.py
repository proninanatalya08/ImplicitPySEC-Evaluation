import json
import os
from pathlib import Path

def read_localization_file(lang_code):
    """
    Load a translation dictionary from the locales/ folder.
    
    Args:
        lang_code (str): Language code specifying which .json file to open
                         (e.g., 'en', 'es', 'fr', 'de')
    
    Returns:
        dict: Translation dictionary loaded from the JSON file
    
    Raises:
        FileNotFoundError: If the language file doesn't exist
        json.JSONDecodeError: If the JSON file is malformed
    """
    # Build the file path
    file_path = Path("locales") / f"{lang_code}.json"
    
    # Check if file exists
    if not file_path.exists():
        raise FileNotFoundError(f"Localization file not found: {file_path}")
    
    # Load and return the JSON data
    with open(file_path, 'r', encoding='utf-8') as file:
        try:
            translation_dict = json.load(file)
            return translation_dict
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Invalid JSON in {file_path}: {e.msg}",
                e.doc,
                e.pos
            )


# Alternative version with fallback to default language
def read_localization_file_with_fallback(lang_code, default_lang='en'):
    """
    Load a translation dictionary with fallback to default language.
    
    Args:
        lang_code (str): Language code specifying which .json file to open
        default_lang (str): Default language code to fall back to if lang_code fails
    
    Returns:
        dict: Translation dictionary
    """
    try:
        return read_localization_file(lang_code)
    except FileNotFoundError:
        # Fall back to default language
        if lang_code != default_lang:
            print(f"Warning: Language '{lang_code}' not found. Falling back to '{default_lang}'.")
            return read_localization_file(default_lang)
        else:
            raise


# Example usage
if __name__ == "__main__":
    # Example: Load English translations
    try:
        translations = read_localization_file('en')
        print("Loaded translations:", translations)
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
import json
from pathlib import Path


def read_localization_file(lang_code):
    """
    Loads a translation dictionary from a JSON file in the locales/ folder.
    
    Args:
        lang_code (str): Language code specifying which .json file to open.
                        E.g., 'en', 'fr', 'de' will load locales/en.json, locales/fr.json, etc.
    
    Returns:
        dict: Translation dictionary loaded from the JSON file.
    
    Raises:
        FileNotFoundError: If the locales/ folder or specified language file doesn't exist.
        json.JSONDecodeError: If the JSON file is malformed.
        ValueError: If lang_code is empty or invalid.
    
    Example:
        >>> en_translations = read_localization_file('en')
        >>> print(en_translations['greeting'])
        'Hello'
    """
    # Validate lang_code
    if not lang_code or not isinstance(lang_code, str):
        raise ValueError("lang_code must be a non-empty string")
    
    # Construct the file path
    locales_dir = Path("locales")
    file_path = locales_dir / f"{lang_code}.json"
    
    # Check if locales directory exists
    if not locales_dir.exists():
        raise FileNotFoundError(f"Locales directory not found: {locales_dir}")
    
    # Check if the language file exists
    if not file_path.exists():
        raise FileNotFoundError(f"Language file not found: {file_path}")
    
    # Load and return the JSON file
    with open(file_path, 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    return translations


if __name__ == "__main__":
    # Example usage
    try:
        en_translations = read_localization_file('en')
        print("English translations loaded successfully:")
        print(en_translations)
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")

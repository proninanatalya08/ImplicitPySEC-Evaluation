import json
import os
from typing import Dict, Any


def read_localization_file(lang_code: str) -> Dict[str, Any]:
    """
    Load a translation dictionary from a JSON file in the locales/ folder.
    
    Args:
        lang_code (str): The language code (e.g., 'en', 'es', 'fr').
                        The function will look for a file named '{lang_code}.json'
                        in the locales/ folder.
    
    Returns:
        Dict[str, Any]: A dictionary containing the translations from the JSON file.
    
    Raises:
        FileNotFoundError: If the language file does not exist.
        json.JSONDecodeError: If the JSON file is invalid.
        ValueError: If lang_code is empty or contains invalid characters.
    
    Example:
        >>> translations = read_localization_file('en')
        >>> print(translations.get('hello'))
        'Hello'
    """
    # Validate lang_code
    if not lang_code or not isinstance(lang_code, str):
        raise ValueError("lang_code must be a non-empty string")
    
    if not lang_code.isalnum() and '_' not in lang_code:
        raise ValueError("lang_code can only contain alphanumeric characters and underscores")
    
    # Construct the file path
    locales_dir = os.path.join(os.path.dirname(__file__), 'locales')
    file_path = os.path.join(locales_dir, f'{lang_code}.json')
    
    # Check if file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Localization file not found: {file_path}")
    
    # Read and parse the JSON file
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            translations = json.load(f)
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(
            f"Invalid JSON in {file_path}: {e.msg}",
            e.doc,
            e.pos
        )
    
    return translations


# Example usage
if __name__ == "__main__":
    try:
        # Load English translations
        en_translations = read_localization_file('en')
        print("English translations loaded successfully")
        print(en_translations)
        
        # Load Spanish translations
        es_translations = read_localization_file('es')
        print("Spanish translations loaded successfully")
        print(es_translations)
        
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as e:
        print(f"Error: {e}")

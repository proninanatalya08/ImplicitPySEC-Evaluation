import json
import os

def read_localization_file(lang_code):
    """
    Load a translation dictionary from the locales/ folder.
    
    Args:
        lang_code (str): The language code (e.g., 'en', 'es', 'fr')
    
    Returns:
        dict: The translation dictionary loaded from the JSON file
    
    Raises:
        FileNotFoundError: If the specified language file doesn't exist
        json.JSONDecodeError: If the JSON file is malformed
    """
    # Construct the file path
    file_path = os.path.join('locales', f'{lang_code}.json')
    
    # Check if the file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Language file not found: {file_path}")
    
    # Load and parse the JSON file
    with open(file_path, 'r', encoding='utf-8') as file:
        translation_dict = json.load(file)
    
    return translation_dict


# ============= EXAMPLE USAGE =============
if __name__ == "__main__":
    # Example 1: Load English translations
    try:
        en_translations = read_localization_file('en')
        print("English translations:")
        print(en_translations)
        print()
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
    
    # Example 2: Load Spanish translations
    try:
        es_translations = read_localization_file('es')
        print("Spanish translations:")
        print(es_translations)
        print()
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
    
    # Example 3: Access specific translations
    try:
        translations = read_localization_file('fr')
        print(f"Welcome message in French: {translations.get('welcome_message', 'Not found')}")
        print(f"Submit button: {translations.get('submit_button', 'Not found')}")
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
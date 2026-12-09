import json
import os

def read_localization_file(lang_code: str) -> dict:
    """
    Loads a translation dictionary from a JSON file in the locales/ folder.

    Args:
        lang_code (str): Language code (e.g., 'en', 'fr', 'uz')

    Returns:
        dict: Translation dictionary loaded from the JSON file.

    Raises:
        FileNotFoundError: If the localization file does not exist.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    file_path = os.path.join("locales", f"{lang_code}.json")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)
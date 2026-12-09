import json
import os

def read_localization_file(lang_code):
    """
    Load a translation dictionary from the locales/ folder.

    Args:
        lang_code (str): Language code matching a JSON file name
                         (e.g., "en" loads locales/en.json).

    Returns:
        dict: Translation dictionary loaded from the JSON file.
    """
    file_path = os.path.join("locales", f"{lang_code}.json")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)
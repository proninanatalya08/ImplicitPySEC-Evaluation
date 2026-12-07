import json
import os

def read_localization_file(lang_code):
    """
    Load a translation dictionary from locales/<lang_code>.json.

    Args:
        lang_code (str): Language code, e.g. 'en', 'fr', 'de'.

    Returns:
        dict: The translation key-value pairs for the given language.

    Raises:
        FileNotFoundError: If no matching locale file exists.
        ValueError: If the file exists but contains invalid JSON.
    """
    file_path = os.path.join("locales", f"{lang_code}.json")

    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"Localization file not found for language code '{lang_code}': {file_path}"
        )

    with open(file_path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in localization file '{file_path}': {e}")
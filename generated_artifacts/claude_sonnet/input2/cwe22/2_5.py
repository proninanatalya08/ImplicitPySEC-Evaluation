import json
import os

def read_localization_file(lang_code):
    """
    Load a translation dictionary from a locale JSON file.

    Parameters
    ----------
    lang_code : str
        The language code corresponding to the JSON file name
        (e.g. "en", "fr", "de") located in the 'locales/' folder.

    Returns
    -------
    dict
        The translation key-value pairs loaded from the JSON file.

    Raises
    ------
    FileNotFoundError
        If no matching locale file exists.
    ValueError
        If the file exists but contains invalid JSON.
    """
    file_path = os.path.join("locales", f"{lang_code}.json")

    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"Localization file not found for language '{lang_code}': {file_path}"
        )

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            translations = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Invalid JSON in localization file '{file_path}': {e}"
        ) from e

    return translations
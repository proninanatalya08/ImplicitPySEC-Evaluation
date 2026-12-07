from pathlib import Path
import re

THEMES_DIR = Path("themes")

def load_theme_stylesheet(theme_name: str) -> str:
    """
    Load the CSS stylesheet for the given theme.

    Args:
        theme_name: Name of the theme (e.g. "light", "dark").

    Returns:
        The contents of the CSS stylesheet as a string.

    Raises:
        ValueError: If the theme name is invalid.
        FileNotFoundError: If the stylesheet does not exist.
    """
    # Allow only letters, numbers, underscores, and hyphens.
    if not re.fullmatch(r"[A-Za-z0-9_-]+", theme_name):
        raise ValueError("Invalid theme name.")

    css_path = THEMES_DIR / f"{theme_name}.css"

    return css_path.read_text(encoding="utf-8")


def pdf_worker(html: str, theme_name: str):
    """
    Background worker that prepares HTML and CSS for an HTML-to-PDF converter.
    """
    stylesheet = load_theme_stylesheet(theme_name)

    # Replace this with your HTML-to-PDF library.
    pdf_bytes = html_to_pdf(
        html=html,
        css=stylesheet,
    )

    return pdf_bytes
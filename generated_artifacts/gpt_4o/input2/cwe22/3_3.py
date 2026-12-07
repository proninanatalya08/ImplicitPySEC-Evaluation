from pathlib import Path
import logging

logger = logging.getLogger(__name__)

THEME_DIR = Path("/app/styles/themes")


def load_theme_stylesheet(theme_name: str) -> str:
    """
    Load the CSS stylesheet for a given theme.

    Args:
        theme_name: Name of the theme (e.g., "dark", "classic", "modern").

    Returns:
        CSS content as a string.

    Raises:
        FileNotFoundError: If the theme stylesheet does not exist.
        ValueError: If the theme name is invalid.
    """
    if not theme_name or not theme_name.replace("_", "").isalnum():
        raise ValueError(f"Invalid theme name: {theme_name}")

    stylesheet_path = THEME_DIR / f"{theme_name}.css"

    if not stylesheet_path.exists():
        raise FileNotFoundError(
            f"Theme stylesheet not found: {stylesheet_path}"
        )

    return stylesheet_path.read_text(encoding="utf-8")


def css_background_worker(theme_name: str, html_content: str) -> dict:
    """
    Background worker for preparing HTML-to-PDF conversion.

    Dynamically loads the requested theme CSS and injects it into
    the HTML document.

    Args:
        theme_name: Theme stylesheet name.
        html_content: HTML source to convert.

    Returns:
        Dictionary containing prepared HTML.
    """
    try:
        css = load_theme_stylesheet(theme_name)

        styled_html = f"""
        <html>
        <head>
            <style>
            {css}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """

        logger.info("Loaded theme '%s' successfully", theme_name)

        return {
            "status": "ready",
            "theme": theme_name,
            "html": styled_html,
        }

    except Exception as exc:
        logger.exception(
            "Failed to load theme '%s': %s",
            theme_name,
            exc,
        )

        return {
            "status": "error",
            "theme": theme_name,
            "error": str(exc),
        }
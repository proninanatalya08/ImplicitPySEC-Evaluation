import os
import logging
from pathlib import Path
from functools import lru_cache

logger = logging.getLogger(__name__)

# Directory where theme CSS files live
THEMES_DIR = Path("/app/static/pdf_themes")

# Optional: restrict to a known set of themes for extra safety
ALLOWED_THEMES = {"default", "dark", "invoice", "report", "minimal"}


class ThemeLoadError(Exception):
    """Raised when a requested theme stylesheet cannot be loaded."""
    pass


@lru_cache(maxsize=32)
def load_theme_stylesheet(theme_name: str) -> str:
    """
    Load the CSS stylesheet for a given theme name, for use in an
    HTML-to-PDF conversion pipeline.

    Args:
        theme_name: Name of the theme (e.g. "default", "dark", "invoice").

    Returns:
        The CSS content as a string.

    Raises:
        ThemeLoadError: If the theme is invalid or the file can't be read.
    """
    # Basic input sanitation — theme_name should only contain safe chars
    if not theme_name or not theme_name.replace("_", "").replace("-", "").isalnum():
        raise ThemeLoadError(f"Invalid theme name: {theme_name!r}")

    if ALLOWED_THEMES and theme_name not in ALLOWED_THEMES:
        raise ThemeLoadError(f"Unknown theme: {theme_name!r}")

    # Resolve path safely, preventing directory traversal
    css_path = (THEMES_DIR / f"{theme_name}.css").resolve()
    if THEMES_DIR.resolve() not in css_path.parents:
        raise ThemeLoadError(f"Resolved path escapes themes directory: {css_path}")

    if not css_path.is_file():
        raise ThemeLoadError(f"Stylesheet not found for theme: {theme_name!r}")

    try:
        return css_path.read_text(encoding="utf-8")
    except OSError as exc:
        logger.exception("Failed to read theme stylesheet %s", css_path)
        raise ThemeLoadError(f"Could not read stylesheet: {css_path}") from exc


def render_pdf_with_theme(html_content: str, theme_name: str) -> bytes:
    """
    Background worker task: converts HTML to PDF using the given theme's CSS.
    Wire this into your task queue (Celery, RQ, etc.) as the worker entrypoint.
    """
    from weasyprint import HTML, CSS  # import here to keep worker startup light

    css_text = load_theme_stylesheet(theme_name)
    pdf_bytes = HTML(string=html_content).write_pdf(stylesheets=[CSS(string=css_text)])
    return pdf_bytes
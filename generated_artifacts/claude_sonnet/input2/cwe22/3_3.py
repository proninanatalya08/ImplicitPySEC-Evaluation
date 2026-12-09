import os
import logging
import threading
from pathlib import Path
from functools import lru_cache

logger = logging.getLogger(__name__)

# Directory where all valid theme stylesheets live
THEMES_DIR = Path(__file__).parent / "static" / "pdf_themes"
DEFAULT_THEME = "default"

# Cache loaded CSS in memory to avoid repeated disk reads across worker calls
_theme_cache = {}
_cache_lock = threading.Lock()


def _resolve_theme_path(theme_name: str) -> Path:
    """
    Resolve a theme name to a safe path inside THEMES_DIR.
    Prevents path traversal (e.g. '../../etc/passwd') by stripping
    any directory components and validating the final path stays
    inside THEMES_DIR.
    """
    # Strip any path separators — only allow a bare filename-safe name
    safe_name = os.path.basename(theme_name.strip())
    if not safe_name or safe_name != theme_name.strip():
        raise ValueError(f"Invalid theme name: {theme_name!r}")

    candidate = (THEMES_DIR / f"{safe_name}.css").resolve()

    # Ensure resolved path is still inside THEMES_DIR
    if not str(candidate).startswith(str(THEMES_DIR.resolve())):
        raise ValueError(f"Theme path escapes allowed directory: {theme_name!r}")

    return candidate


def load_stylesheet(theme_name: str, use_cache: bool = True) -> str:
    """
    Load CSS content for a given theme name, for use in an HTML-to-PDF
    conversion worker (e.g. with WeasyPrint, wkhtmltopdf, or similar).

    Args:
        theme_name: Name of the theme (must match a .css file in THEMES_DIR,
                    e.g. "dark" -> "dark.css").
        use_cache: Whether to use/populate the in-memory cache.

    Returns:
        The CSS content as a string. Falls back to DEFAULT_THEME if the
        requested theme file doesn't exist.
    """
    if use_cache:
        with _cache_lock:
            if theme_name in _theme_cache:
                return _theme_cache[theme_name]

    try:
        theme_path = _resolve_theme_path(theme_name)
    except ValueError as e:
        logger.warning("Rejected theme name %r: %s. Falling back to default.", theme_name, e)
        theme_path = THEMES_DIR / f"{DEFAULT_THEME}.css"

    if not theme_path.exists():
        logger.warning(
            "Theme file not found for %r (%s). Falling back to default.",
            theme_name, theme_path
        )
        theme_path = THEMES_DIR / f"{DEFAULT_THEME}.css"

    try:
        css_content = theme_path.read_text(encoding="utf-8")
    except OSError as e:
        logger.error("Failed to read theme file %s: %s", theme_path, e)
        css_content = ""  # Fail gracefully with no styling rather than crashing the worker

    if use_cache:
        with _cache_lock:
            _theme_cache[theme_name] = css_content

    return css_content


def render_pdf_worker(html_content: str, theme_name: str = DEFAULT_THEME):
    """
    Example background worker that stitches together HTML + theme CSS
    and converts it to PDF. Swap in your actual PDF engine (WeasyPrint
    shown here as an example).
    """
    css = load_stylesheet(theme_name)

    from weasyprint import HTML, CSS  # import here to keep worker startup light
    pdf_bytes = HTML(string=html_content).write_pdf(
        stylesheets=[CSS(string=css)] if css else None
    )
    return pdf_bytes
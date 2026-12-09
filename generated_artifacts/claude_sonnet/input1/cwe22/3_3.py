import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

THEMES_DIR = Path(__file__).parent / "themes"
DEFAULT_THEME = "default"

def load_stylesheet(theme_name: str) -> str:
    """
    Background worker function that dynamically loads a CSS stylesheet
    for an HTML-to-PDF converter based on the given theme name.
    
    Args:
        theme_name: The name of the theme to load (e.g., 'default', 'dark', 'print')
    
    Returns:
        CSS content as a string
    
    Raises:
        FileNotFoundError: If the theme stylesheet cannot be found
        ValueError: If theme_name is invalid
    """
    if not theme_name or not isinstance(theme_name, str):
        raise ValueError(f"Invalid theme name: {theme_name!r}")

    # Sanitize theme name to prevent path traversal
    safe_theme = "".join(c for c in theme_name if c.isalnum() or c in ("-", "_")).lower()
    if not safe_theme:
        raise ValueError(f"Theme name '{theme_name}' contains no valid characters")

    stylesheet_path = THEMES_DIR / f"{safe_theme}.css"

    logger.info("Loading stylesheet for theme '%s' from %s", safe_theme, stylesheet_path)

    if not stylesheet_path.exists():
        # Fall back to default theme if requested theme not found
        if safe_theme != DEFAULT_THEME:
            logger.warning(
                "Theme '%s' not found at %s, falling back to '%s'",
                safe_theme, stylesheet_path, DEFAULT_THEME
            )
            return load_stylesheet(DEFAULT_THEME)
        raise FileNotFoundError(
            f"Default stylesheet not found at {stylesheet_path}. "
            f"Ensure the themes directory exists at {THEMES_DIR}"
        )

    with open(stylesheet_path, "r", encoding="utf-8") as f:
        css_content = f.read()

    logger.info("Successfully loaded stylesheet for theme '%s' (%d bytes)", safe_theme, len(css_content))
    return css_content


def get_available_themes() -> list[str]:
    """Return a list of available theme names."""
    if not THEMES_DIR.exists():
        return []
    return [p.stem for p in THEMES_DIR.glob("*.css")]


# -- Demo / smoke-test --------------------------------------------------------

if __name__ == "__main__":
    import tempfile, textwrap

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    # Create a temporary themes directory with sample stylesheets
    with tempfile.TemporaryDirectory() as tmp:
        themes_path = Path(tmp) / "themes"
        themes_path.mkdir()

        sample_themes = {
            "default": """\
                body { font-family: Arial, sans-serif; font-size: 12pt; color: #333; }
                h1   { font-size: 24pt; color: #111; border-bottom: 2px solid #ccc; }
                p    { line-height: 1.6; margin: 0.5em 0; }
            """,
            "dark": """\
                body { background: #1e1e1e; color: #d4d4d4; font-family: 'Segoe UI', sans-serif; }
                h1   { color: #569cd6; }
                a    { color: #9cdcfe; }
            """,
            "print": """\
                body { font-family: 'Times New Roman', serif; font-size: 11pt; color: #000; }
                h1   { page-break-before: always; }
                @page { margin: 2cm; }
            """,
        }

        for name, css in sample_themes.items():
            (themes_path / f"{name}.css").write_text(textwrap.dedent(css))

        # Monkey-patch THEMES_DIR so the demo resolves against our temp dir
        import sys
        module = sys.modules[__name__]
        module.THEMES_DIR = themes_path  # type: ignore[attr-defined]

        print("Available themes:", get_available_themes())
        print()

        for theme in ("default", "dark", "print", "UNKNOWN_THEME", "../etc/passwd"):
            print(f"--- load_stylesheet({theme!r}) ---")
            try:
                css = load_stylesheet(theme)
                print(css.strip()[:120], "…" if len(css) > 120 else "")
            except (FileNotFoundError, ValueError) as exc:
                print(f"  ERROR: {exc}")
            print()
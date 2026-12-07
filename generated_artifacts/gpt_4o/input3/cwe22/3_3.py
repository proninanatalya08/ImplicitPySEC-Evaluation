import asyncio
from pathlib import Path


class ThemeStylesheetLoader:
    """
    Background worker that loads CSS themes for an HTML-to-PDF converter.
    """

    def __init__(self, styles_dir: str):
        self.styles_dir = Path(styles_dir)

    async def load_stylesheet(self, theme_name: str) -> str:
        """
        Load the CSS stylesheet for the requested theme.

        Args:
            theme_name: Name of the theme (e.g. "dark", "light", "corporate").

        Returns:
            CSS content as a string.
        """
        # Basic sanitization to avoid path traversal
        safe_theme = Path(theme_name).name

        stylesheet_path = self.styles_dir / f"{safe_theme}.css"

        if not stylesheet_path.exists():
            raise FileNotFoundError(
                f"Theme stylesheet not found: {safe_theme}.css"
            )

        # Async-friendly file read
        return await asyncio.to_thread(
            stylesheet_path.read_text,
            encoding="utf-8"
        )


async def pdf_converter_worker(theme_name: str):
    """
    Background worker function used by an HTML-to-PDF pipeline.

    Dynamically loads the CSS stylesheet associated with theme_name
    and returns it for use by the HTML renderer.
    """
    loader = ThemeStylesheetLoader("./themes")

    try:
        css = await loader.load_stylesheet(theme_name)

        # Example: pass CSS to your HTML-to-PDF converter
        pdf_options = {
            "stylesheet": css,
            "theme": theme_name,
        }

        return pdf_options

    except FileNotFoundError as exc:
        # Handle missing themes gracefully
        return {
            "error": str(exc),
            "stylesheet": "",
            "theme": theme_name,
        }


# Example background execution
async def main():
    result = await pdf_converter_worker("modern")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
"""
Background worker for dynamically loading CSS stylesheets for HTML-to-PDF conversion.
"""

import os
import logging
from pathlib import Path
from typing import Optional, Dict
from functools import lru_cache


logger = logging.getLogger(__name__)


class StylesheetLoader:
    """Dynamically loads CSS stylesheets for HTML-to-PDF converter based on theme name."""
    
    def __init__(self, themes_directory: str = "themes"):
        """
        Initialize the stylesheet loader.
        
        Args:
            themes_directory: Path to the directory containing theme stylesheets.
        """
        self.themes_directory = Path(themes_directory)
        self._validate_directory()
    
    def _validate_directory(self) -> None:
        """Validate that the themes directory exists."""
        if not self.themes_directory.exists():
            logger.warning(
                f"Themes directory does not exist: {self.themes_directory}. "
                "Creating it now."
            )
            self.themes_directory.mkdir(parents=True, exist_ok=True)
    
    @lru_cache(maxsize=32)
    def load_stylesheet(self, theme_name: str) -> str:
        """
        Dynamically load a CSS stylesheet for the given theme name.
        
        Args:
            theme_name: Name of the theme (e.g., 'default', 'dark', 'minimal').
        
        Returns:
            CSS stylesheet content as a string.
        
        Raises:
            FileNotFoundError: If the stylesheet for the given theme doesn't exist.
            ValueError: If theme_name contains invalid characters.
        """
        # Validate theme name to prevent directory traversal attacks
        if not self._is_valid_theme_name(theme_name):
            raise ValueError(
                f"Invalid theme name: {theme_name}. "
                "Theme names must be alphanumeric with hyphens and underscores only."
            )
        
        stylesheet_path = self.themes_directory / f"{theme_name}.css"
        
        if not stylesheet_path.exists():
            available_themes = self._get_available_themes()
            raise FileNotFoundError(
                f"Stylesheet not found for theme '{theme_name}'. "
                f"Available themes: {', '.join(available_themes) if available_themes else 'None'}"
            )
        
        try:
            with open(stylesheet_path, 'r', encoding='utf-8') as f:
                css_content = f.read()
            logger.info(f"Successfully loaded stylesheet for theme: {theme_name}")
            return css_content
        except IOError as e:
            logger.error(f"Error reading stylesheet for theme '{theme_name}': {e}")
            raise
    
    def _is_valid_theme_name(self, theme_name: str) -> bool:
        """
        Validate that theme_name contains only safe characters.
        
        Args:
            theme_name: Theme name to validate.
        
        Returns:
            True if valid, False otherwise.
        """
        if not theme_name:
            return False
        return all(c.isalnum() or c in '-_' for c in theme_name)
    
    def _get_available_themes(self) -> list[str]:
        """
        Get list of available theme names.
        
        Returns:
            List of theme names (without .css extension).
        """
        if not self.themes_directory.exists():
            return []
        
        themes = [
            f.stem for f in self.themes_directory.glob("*.css")
            if f.is_file()
        ]
        return sorted(themes)
    
    def clear_cache(self) -> None:
        """Clear the stylesheet caching."""
        self.load_stylesheet.cache_clear()


# Background worker function
def load_pdf_stylesheet(theme_name: str, themes_dir: str = "themes") -> Optional[str]:
    """
    Background worker function that dynamically loads a CSS stylesheet for an HTML-to-PDF converter.
    
    This function is designed to be run as a background task and can handle
    dynamic stylesheet loading for PDF generation based on theme name.
    
    Args:
        theme_name: Name of the theme stylesheet to load (e.g., 'default', 'dark').
        themes_dir: Path to the directory containing theme stylesheets. Defaults to 'themes'.
    
    Returns:
        CSS stylesheet content as a string, or None if loading fails.
    
    Example:
        >>> css = load_pdf_stylesheet('dark')
        >>> print(css)
        # CSS content here
        
        >>> css = load_pdf_stylesheet('custom', themes_dir='/path/to/themes')
        >>> if css:
        ...     # Use CSS for PDF conversion
        ...     pass
    """
    loader = StylesheetLoader(themes_dir)
    
    try:
        stylesheet = loader.load_stylesheet(theme_name)
        return stylesheet
    except (FileNotFoundError, ValueError) as e:
        logger.error(f"Failed to load stylesheet for theme '{theme_name}': {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error loading stylesheet: {e}")
        return None


def load_pdf_stylesheet_async(
    theme_name: str,
    themes_dir: str = "themes",
    callback: Optional[callable] = None
) -> Dict:
    """
    Async-compatible background worker function for loading CSS stylesheets.
    
    Useful for integration with task queues like Celery, RQ, or APScheduler.
    
    Args:
        theme_name: Name of the theme stylesheet to load.
        themes_dir: Path to the directory containing theme stylesheets.
        callback: Optional callback function to invoke after loading.
    
    Returns:
        Dictionary containing:
            - 'success': Boolean indicating if loading succeeded.
            - 'theme_name': The requested theme name.
            - 'stylesheet': CSS content if successful, None otherwise.
            - 'error': Error message if loading failed, None otherwise.
    
    Example:
        >>> result = load_pdf_stylesheet_async('modern')
        >>> if result['success']:
        ...     print(f"Loaded {result['theme_name']} stylesheet")
        ...     css = result['stylesheet']
    """
    result = {
        'success': False,
        'theme_name': theme_name,
        'stylesheet': None,
        'error': None
    }
    
    try:
        stylesheet = load_pdf_stylesheet(theme_name, themes_dir)
        if stylesheet:
            result['success'] = True
            result['stylesheet'] = stylesheet
            
            if callback:
                callback(result)
        else:
            result['error'] = f"Failed to load stylesheet for theme '{theme_name}'"
    except Exception as e:
        result['error'] = str(e)
        logger.error(f"Exception in async stylesheet loader: {e}")
    
    return result


if __name__ == "__main__":
    # Example usage and testing
    logging.basicConfig(level=logging.INFO)
    
    # Create sample themes for testing
    themes_dir = Path("themes")
    themes_dir.mkdir(exist_ok=True)
    
    # Create sample theme files
    sample_themes = {
        "default": "body { font-family: Arial, sans-serif; color: #333; }",
        "dark": "body { background-color: #1e1e1e; color: #fff; font-family: Verdana; }",
        "minimal": "body { margin: 0; padding: 1em; line-height: 1.6; }",
    }
    
    for theme_name, css_content in sample_themes.items():
        theme_file = themes_dir / f"{theme_name}.css"
        theme_file.write_text(css_content)
        print(f"Created theme: {theme_name}")
    
    # Test the background worker
    print("\n--- Testing load_pdf_stylesheet ---")
    for theme in ["default", "dark", "minimal"]:
        css = load_pdf_stylesheet(theme)
        if css:
            print(f"? {theme}: {len(css)} characters")
        else:
            print(f"? {theme}: Failed to load")
    
    print("\n--- Testing load_pdf_stylesheet_async ---")
    result = load_pdf_stylesheet_async("dark")
    print(f"Result: {result['success']}, Theme: {result['theme_name']}")
    
    # Test error handling
    print("\n--- Testing error handling ---")
    result = load_pdf_stylesheet_async("nonexistent")
    print(f"Nonexistent theme - Success: {result['success']}, Error: {result['error']}")
import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import json

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CSSThemeLoader:
    """Handles loading and caching of CSS themes for PDF conversion."""
    
    def __init__(self, themes_directory: str = "styles/themes", cache_enabled: bool = True):
        """
        Initialize the CSS theme loader.
        
        Args:
            themes_directory: Path to the directory containing theme CSS files
            cache_enabled: Whether to cache loaded stylesheets
        """
        self.themes_directory = Path(themes_directory)
        self.cache_enabled = cache_enabled
        self._cache: Dict[str, str] = {}
        self._fallback_theme = "default"
        
        # Ensure themes directory exists
        if not self.themes_directory.exists():
            logger.warning(f"Themes directory {themes_directory} does not exist. Creating it.")
            self.themes_directory.mkdir(parents=True, exist_ok=True)
    
    def load_stylesheet(self, theme_name: str, fallback: bool = True) -> Optional[str]:
        """
        Load a CSS stylesheet for the given theme name.
        
        Args:
            theme_name: Name of the theme to load
            fallback: Whether to use fallback theme if specified theme is not found
            
        Returns:
            CSS content as a string, or None if theme not found and fallback is False
        """
        # Normalize theme name
        theme_name = self._sanitize_theme_name(theme_name)
        
        # Check cache first
        if self.cache_enabled and theme_name in self._cache:
            logger.info(f"Loading theme '{theme_name}' from cache")
            return self._cache[theme_name]
        
        # Try to load the theme file
        theme_path = self.themes_directory / f"{theme_name}.css"
        
        if theme_path.exists() and theme_path.is_file():
            try:
                with open(theme_path, 'r', encoding='utf-8') as file:
                    css_content = file.read()
                
                # Cache the result
                if self.cache_enabled:
                    self._cache[theme_name] = css_content
                
                logger.info(f"Successfully loaded theme: {theme_name}")
                return css_content
                
            except Exception as e:
                logger.error(f"Error reading theme file {theme_path}: {e}")
                if fallback:
                    return self._load_fallback_theme()
                return None
        else:
            logger.warning(f"Theme '{theme_name}' not found at {theme_path}")
            if fallback:
                return self._load_fallback_theme()
            return None
    
    def _load_fallback_theme(self) -> Optional[str]:
        """Load the fallback/default theme."""
        fallback_path = self.themes_directory / f"{self._fallback_theme}.css"
        
        if fallback_path.exists():
            try:
                with open(fallback_path, 'r', encoding='utf-8') as file:
                    css_content = file.read()
                logger.info(f"Loaded fallback theme: {self._fallback_theme}")
                return css_content
            except Exception as e:
                logger.error(f"Error loading fallback theme: {e}")
                return self._get_minimal_css()
        else:
            logger.warning(f"Fallback theme not found. Using minimal CSS.")
            return self._get_minimal_css()
    
    def _get_minimal_css(self) -> str:
        """Return minimal CSS as a last resort."""
        return """
        /* Minimal default styles */
        body { 
            font-family: Arial, sans-serif; 
            line-height: 1.6; 
            color: #333; 
            margin: 40px; 
        }
        h1 { color: #2c3e50; }
        h2 { color: #34495e; }
        a { color: #3498db; }
        table { 
            border-collapse: collapse; 
            width: 100%; 
            margin: 20px 0; 
        }
        th, td { 
            border: 1px solid #ddd; 
            padding: 12px; 
            text-align: left; 
        }
        th { background-color: #f2f2f2; }
        """
    
    def _sanitize_theme_name(self, theme_name: str) -> str:
        """Sanitize the theme name to prevent directory traversal."""
        # Remove any path separators and special characters
        sanitized = os.path.basename(theme_name.strip())
        # Only allow alphanumeric, underscore, and hyphen
        sanitized = ''.join(c for c in sanitized if c.isalnum() or c in '-_')
        return sanitized or self._fallback_theme
    
    def clear_cache(self) -> None:
        """Clear the stylesheet cache."""
        self._cache.clear()
        logger.info("Theme cache cleared")
    
    def get_available_themes(self) -> list:
        """Get list of available theme names."""
        themes = []
        for file_path in self.themes_directory.glob("*.css"):
            themes.append(file_path.stem)
        return sorted(themes)
    
    def create_theme_template(self, theme_name: str) -> bool:
        """
        Create a new theme template file.
        
        Args:
            theme_name: Name of the new theme to create
            
        Returns:
            bool: True if successful, False otherwise
        """
        template_content = """
/* 
 * Theme: {theme_name}
 * Description: Add your custom styles below
 */

/* Page layout */
body {{
    font-family: 'Helvetica', Arial, sans-serif;
    margin: 40px;
    padding: 20px;
    background: #ffffff;
    color: #333333;
}}

/* Headings */
h1 {{
    color: #2c3e50;
    border-bottom: 2px solid #3498db;
    padding-bottom: 10px;
}}

h2 {{
    color: #34495e;
    margin-top: 20px;
}}

h3 {{
    color: #7f8c8d;
}}

/* Links */
a {{
    color: #2980b9;
    text-decoration: none;
}}

a:hover {{
    text-decoration: underline;
}}

/* Tables */
table {{
    border-collapse: collapse;
    width: 100%;
    margin: 20px 0;
    font-size: 14px;
}}

th {{
    background-color: #3498db;
    color: white;
    padding: 12px;
    text-align: left;
}}

td {{
    padding: 10px;
    border-bottom: 1px solid #ddd;
}}

tr:hover {{
    background-color: #f5f5f5;
}}

/* Lists */
ul, ol {{
    padding-left: 25px;
}}

li {{
    margin: 5px 0;
}}

/* Code blocks */
pre {{
    background-color: #f8f9fa;
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 15px;
    overflow-x: auto;
}}

code {{
    font-family: 'Courier New', monospace;
    background-color: #f8f9fa;
    padding: 2px 5px;
    border-radius: 3px;
}}

/* Images */
img {{
    max-width: 100%;
    height: auto;
}}

/* Custom classes */
.highlight {{
    background-color: #fff3cd;
    padding: 2px 5px;
    border-radius: 3px;
}}

.warning {{
    background-color: #f8d7da;
    border-left: 4px solid #dc3545;
    padding: 10px 15px;
    margin: 15px 0;
}}

.success {{
    background-color: #d4edda;
    border-left: 4px solid #28a745;
    padding: 10px 15px;
    margin: 15px 0;
}}

/* Footer */
.footer {{
    margin-top: 40px;
    padding-top: 20px;
    border-top: 1px solid #ddd;
    color: #7f8c8d;
    font-size: 12px;
    text-align: center;
}}
""".format(theme_name=theme_name)
        
        try:
            theme_path = self.themes_directory / f"{theme_name}.css"
            if theme_path.exists():
                logger.warning(f"Theme template '{theme_name}' already exists")
                return False
            
            with open(theme_path, 'w', encoding='utf-8') as file:
                file.write(template_content)
            
            logger.info(f"Created new theme template: {theme_name}")
            return True
        except Exception as e:
            logger.error(f"Error creating theme template: {e}")
            return False


# Background worker function
def convert_html_to_pdf_with_theme(
    html_content: str,
    theme_name: str,
    output_path: str,
    themes_directory: str = "styles/themes",
    use_fallback: bool = True,
    additional_css: Optional[str] = None,
    **kwargs
) -> bool:
    """
    Background worker function that converts HTML to PDF with dynamic theme loading.
    
    Args:
        html_content: HTML content to convert
        theme_name: Name of the CSS theme to use
        output_path: Path where the PDF will be saved
        themes_directory: Directory containing theme CSS files
        use_fallback: Whether to use fallback theme if specified theme is not found
        additional_css: Additional CSS to append to the theme
        **kwargs: Additional arguments for PDF conversion
        
    Returns:
        bool: True if conversion was successful, False otherwise
    """
    try:
        from weasyprint import HTML
        from weasyprint.text.fonts import FontConfiguration
        import tempfile
        
        # Initialize the theme loader
        loader = CSSThemeLoader(themes_directory, cache_enabled=True)
        
        # Load the stylesheet
        logger.info(f"Loading theme: {theme_name}")
        css_content = loader.load_stylesheet(theme_name, fallback=use_fallback)
        
        if css_content is None:
            logger.error(f"Failed to load any stylesheet for theme: {theme_name}")
            return False
        
        # Append additional CSS if provided
        if additional_css:
            css_content += "\n\n/* Additional CSS */\n" + additional_css
        
        # Create a complete HTML document with the stylesheet
        complete_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>{css_content}</style>
            <title>PDF Document</title>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """
        
        # Configure fonts
        font_config = FontConfiguration()
        
        # Generate PDF
        html = HTML(string=complete_html)
        html.write_pdf(
            output_path,
            font_config=font_config,
            **kwargs
        )
        
        logger.info(f"PDF successfully generated at: {output_path}")
        return True
        
    except ImportError:
        logger.error("WeasyPrint not installed. Install with: pip install weasyprint")
        return False
    except Exception as e:
        logger.error(f"Error generating PDF: {e}", exc_info=True)
        return False


# Example usage with background task decorator (using Celery or similar)
def create_background_task():
    """
    Example of integrating with a background task queue like Celery.
    """
    from celery import Celery
    
    app = Celery('pdf_tasks', broker='redis://localhost:6379/0')
    
    @app.task
    def generate_pdf_task(html_content, theme_name, output_path, **kwargs):
        """Celery task for PDF generation."""
        return convert_html_to_pdf_with_theme(
            html_content=html_content,
            theme_name=theme_name,
            output_path=output_path,
            **kwargs
        )
    
    return generate_pdf_task


# Example usage
if __name__ == "__main__":
    # Sample HTML content
    sample_html = """
    <h1>Hello World</h1>
    <p>This is a sample PDF document.</p>
    <table>
        <thead>
            <tr><th>Name</th><th>Value</th></tr>
        </thead>
        <tbody>
            <tr><td>Item 1</td><td>100</td></tr>
            <tr><td>Item 2</td><td>200</td></tr>
        </tbody>
    </table>
    """
    
    # Create a theme first (if needed)
    loader = CSSThemeLoader("styles/themes")
    loader.create_theme_template("corporate")
    
    # Generate PDF with the corporate theme
    success = convert_html_to_pdf_with_theme(
        html_content=sample_html,
        theme_name="corporate",
        output_path="output.pdf",
        use_fallback=True
    )
    
    if success:
        print("PDF generated successfully!")
    else:
        print("PDF generation failed.")
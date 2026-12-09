import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CSSThemeLoader:
    """Handles dynamic loading of CSS themes for PDF generation"""
    
    def __init__(self, themes_directory: str = "themes"):
        """
        Initialize the theme loader.
        
        Args:
            themes_directory: Path to the directory containing theme CSS files
        """
        self.themes_directory = Path(themes_directory)
        self.theme_cache: Dict[str, str] = {}
        self.default_theme = "default"
        
        # Ensure themes directory exists
        self.themes_directory.mkdir(parents=True, exist_ok=True)
    
    def load_theme(self, theme_name: str) -> str:
        """
        Load CSS content for a given theme name.
        
        Args:
            theme_name: Name of the theme to load
            
        Returns:
            CSS content as a string
            
        Raises:
            FileNotFoundError: If theme file doesn't exist
            ValueError: If theme_name is invalid
        """
        if not theme_name:
            raise ValueError("Theme name cannot be empty")
        
        # Sanitize theme name to prevent directory traversal
        sanitized_name = self._sanitize_filename(theme_name)
        
        # Check cache first
        if sanitized_name in self.theme_cache:
            logger.info(f"Loading theme '{sanitized_name}' from cache")
            return self.theme_cache[sanitized_name]
        
        # Construct file path
        css_file = self.themes_directory / f"{sanitized_name}.css"
        
        if not css_file.exists():
            # Fallback to default theme
            logger.warning(f"Theme '{sanitized_name}' not found. Falling back to default theme.")
            css_file = self.themes_directory / f"{self.default_theme}.css"
            
            if not css_file.exists():
                # Create default theme if it doesn't exist
                self._create_default_theme()
                css_file = self.themes_directory / f"{self.default_theme}.css"
        
        # Read CSS content
        try:
            with open(css_file, 'r', encoding='utf-8') as f:
                css_content = f.read()
            
            # Cache the content
            self.theme_cache[sanitized_name] = css_content
            logger.info(f"Successfully loaded theme '{sanitized_name}' from disk")
            
            return css_content
            
        except Exception as e:
            logger.error(f"Error loading theme '{sanitized_name}': {str(e)}")
            raise
    
    def _sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename to prevent directory traversal attacks.
        
        Args:
            filename: Raw filename string
            
        Returns:
            Sanitized filename
        """
        # Remove path separators and dangerous characters
        filename = filename.replace('/', '').replace('\\', '')
        filename = filename.replace('..', '')
        filename = filename.strip()
        
        if not filename:
            raise ValueError("Invalid theme name after sanitization")
        
        return filename
    
    def _create_default_theme(self) -> None:
        """Create a default CSS theme if it doesn't exist."""
        default_css = """
/* Default Theme for PDF Generation */
body {
    font-family: Arial, Helvetica, sans-serif;
    font-size: 12px;
    line-height: 1.6;
    color: #333;
    margin: 40px;
}

h1 {
    font-size: 24px;
    color: #2c3e50;
    border-bottom: 2px solid #3498db;
    padding-bottom: 10px;
}

h2 {
    font-size: 20px;
    color: #2c3e50;
    margin-top: 20px;
}

h3 {
    font-size: 16px;
    color: #34495e;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 20px 0;
}

th, td {
    border: 1px solid #ddd;
    padding: 8px 12px;
    text-align: left;
}

th {
    background-color: #3498db;
    color: white;
}

tr:nth-child(even) {
    background-color: #f9f9f9;
}

a {
    color: #3498db;
    text-decoration: none;
}

img {
    max-width: 100%;
    height: auto;
}

code {
    background-color: #f4f4f4;
    padding: 2px 6px;
    border-radius: 3px;
    font-family: 'Courier New', monospace;
}

pre {
    background-color: #f4f4f4;
    padding: 15px;
    border-radius: 5px;
    overflow-x: auto;
}

.blockquote {
    border-left: 4px solid #3498db;
    padding-left: 15px;
    margin-left: 0;
    color: #555;
}

.page-break {
    page-break-after: always;
}

.footer {
    font-size: 10px;
    color: #777;
    text-align: center;
    margin-top: 30px;
    border-top: 1px solid #ddd;
    padding-top: 10px;
}
"""
        default_path = self.themes_directory / f"{self.default_theme}.css"
        with open(default_path, 'w', encoding='utf-8') as f:
            f.write(default_css)
        logger.info(f"Created default theme at {default_path}")
    
    def reload_theme(self, theme_name: str) -> str:
        """
        Force reload a theme from disk (bypasses cache).
        
        Args:
            theme_name: Name of the theme to reload
            
        Returns:
            CSS content as a string
        """
        sanitized_name = self._sanitize_filename(theme_name)
        
        # Remove from cache if present
        if sanitized_name in self.theme_cache:
            del self.theme_cache[sanitized_name]
            logger.info(f"Removed theme '{sanitized_name}' from cache")
        
        return self.load_theme(theme_name)
    
    def list_available_themes(self) -> list:
        """
        List all available themes in the themes directory.
        
        Returns:
            List of theme names (without .css extension)
        """
        themes = []
        for file in self.themes_directory.glob("*.css"):
            themes.append(file.stem)
        return sorted(themes)


# Background worker function for asynchronous PDF generation
def generate_pdf_background(
    html_content: str,
    theme_name: str,
    output_path: str,
    pdf_options: Optional[Dict[str, Any]] = None,
    themes_directory: str = "themes"
) -> Dict[str, Any]:
    """
    Background worker function that generates a PDF from HTML with dynamic CSS theming.
    
    Args:
        html_content: HTML content to convert to PDF
        theme_name: Name of the CSS theme to apply
        output_path: Path where the PDF will be saved
        pdf_options: Additional PDF generation options (e.g., page size, margins)
        themes_directory: Directory containing theme CSS files
        
    Returns:
        Dictionary with status and output information
    """
    import time
    import weasyprint
    from io import StringIO
    
    result = {
        "status": "pending",
        "output_path": output_path,
        "theme_used": theme_name,
        "error": None,
        "start_time": time.time()
    }
    
    try:
        logger.info(f"Starting PDF generation with theme '{theme_name}'")
        
        # Initialize theme loader
        loader = CSSThemeLoader(themes_directory)
        
        # Load the CSS theme
        css_content = loader.load_theme(theme_name)
        logger.info(f"Loaded CSS theme: {theme_name} ({len(css_content)} bytes)")
        
        # Merge with default options
        options = {
            "page_size": "A4",
            "margin_top": "20mm",
            "margin_bottom": "20mm",
            "margin_left": "20mm",
            "margin_right": "20mm",
            "dpi": 96,
            ** (pdf_options or {})
        }
        
        # Generate PDF using WeasyPrint
        from weasyprint import HTML, CSS
        from weasyprint.text.fonts import FontConfiguration
        
        # Configure fonts
        font_config = FontConfiguration()
        
        # Create HTML object with CSS
        html_doc = HTML(string=html_content)
        css_obj = CSS(string=css_content, font_config=font_config)
        
        # Generate PDF
        pdf_bytes = html_doc.write_pdf(
            stylesheets=[css_obj],
            font_config=font_config,
            **options
        )
        
        # Save PDF
        output_path_obj = Path(output_path)
        output_path_obj.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path_obj, 'wb') as f:
            f.write(pdf_bytes)
        
        result["status"] = "completed"
        result["file_size"] = len(pdf_bytes)
        result["end_time"] = time.time()
        result["processing_time"] = result["end_time"] - result["start_time"]
        
        logger.info(f"PDF generated successfully: {output_path} ({len(pdf_bytes)} bytes)")
        
    except FileNotFoundError as e:
        result["status"] = "failed"
        result["error"] = f"Theme file not found: {str(e)}"
        logger.error(result["error"])
        
    except ValueError as e:
        result["status"] = "failed"
        result["error"] = f"Invalid theme name: {str(e)}"
        logger.error(result["error"])
        
    except Exception as e:
        result["status"] = "failed"
        result["error"] = f"Unexpected error: {str(e)}"
        logger.error(result["error"], exc_info=True)
    
    return result


# Example usage with background task queue (e.g., Celery)
def background_pdf_worker(html_content: str, theme_name: str, output_path: str) -> None:
    """
    Celery-style background worker that processes PDF generation asynchronously.
    
    This function is designed to be used with task queues like Celery, RQ, or Python's
    built-in threading/multiprocessing.
    """
    import threading
    import asyncio
    from queue import Queue
    
    def worker_task():
        """Internal worker task."""
        try:
            result = generate_pdf_background(
                html_content=html_content,
                theme_name=theme_name,
                output_path=output_path,
                themes_directory="themes"
            )
            
            if result["status"] == "completed":
                logger.info(f"Background task completed: {output_path}")
            else:
                logger.error(f"Background task failed: {result['error']}")
                
        except Exception as e:
            logger.error(f"Worker thread error: {str(e)}", exc_info=True)
    
    # Start in a background thread
    thread = threading.Thread(target=worker_task, daemon=True)
    thread.start()
    
    logger.info(f"Background worker started for theme '{theme_name}'")


# Example usage with asyncio
async def async_pdf_worker(html_content: str, theme_name: str, output_path: str) -> Dict[str, Any]:
    """
    Async version of the PDF worker for use with asyncio.
    """
    import concurrent.futures
    
    loop = asyncio.get_event_loop()
    
    with concurrent.futures.ThreadPoolExecutor() as pool:
        result = await loop.run_in_executor(
            pool,
            generate_pdf_background,
            html_content,
            theme_name,
            output_path,
            None,
            "themes"
        )
    
    return result


if __name__ == "__main__":
    # Example usage
    test_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
    </head>
    <body>
        <h1>Test Document</h1>
        <p>This is a test document with theme support.</p>
        <table>
            <tr><th>Name</th><th>Value</th></tr>
            <tr><td>Theme</td><td>Dark</td></tr>
        </table>
    </body>
    </html>
    """
    
    # Generate PDF synchronously
    result = generate_pdf_background(
        html_content=test_html,
        theme_name="dark",
        output_path="output/test.pdf"
    )
    
    print(f"Result: {result}")
name=pdf_worker.py
import os
import logging
from typing import Optional
from pathlib import Path
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CSSStylesheetLoader:
    """Handles dynamic CSS stylesheet loading for HTML-to-PDF conversion."""
    
    def __init__(self, styles_directory: str = "styles"):
        """
        Initialize the stylesheet loader.
        
        Args:
            styles_directory: Path to directory containing CSS files
        """
        self.styles_directory = Path(styles_directory)
        self.loaded_stylesheets = {}
        self._validate_styles_directory()
    
    def _validate_styles_directory(self) -> None:
        """Validate that styles directory exists."""
        if not self.styles_directory.exists():
            raise ValueError(f"Styles directory not found: {self.styles_directory}")
        if not self.styles_directory.is_dir():
            raise ValueError(f"Styles path is not a directory: {self.styles_directory}")
    
    def _get_stylesheet_path(self, theme_name: str) -> Path:
        """
        Safely construct stylesheet path to prevent directory traversal attacks.
        
        Args:
            theme_name: Name of the theme (e.g., 'dark', 'light', 'professional')
            
        Returns:
            Path object for the stylesheet
            
        Raises:
            ValueError: If theme_name contains invalid characters or path traversal attempts
        """
        # Validate theme name: alphanumeric, underscores, hyphens only
        if not all(c.isalnum() or c in '-_' for c in theme_name):
            raise ValueError(f"Invalid theme name: {theme_name}")
        
        stylesheet_path = self.styles_directory / f"{theme_name}.css"
        
        # Ensure path is within styles directory (prevent directory traversal)
        try:
            stylesheet_path.resolve().relative_to(self.styles_directory.resolve())
        except ValueError:
            raise ValueError(f"Invalid theme path: {stylesheet_path}")
        
        return stylesheet_path
    
    def load_stylesheet(self, theme_name: str, cache: bool = True) -> str:
        """
        Load a CSS stylesheet for the given theme.
        
        Args:
            theme_name: Name of the theme to load
            cache: Whether to cache the loaded stylesheet (default: True)
            
        Returns:
            CSS stylesheet content as string
            
        Raises:
            FileNotFoundError: If stylesheet doesn't exist
            IOError: If stylesheet can't be read
        """
        # Check cache first
        if cache and theme_name in self.loaded_stylesheets:
            logger.info(f"Using cached stylesheet for theme: {theme_name}")
            return self.loaded_stylesheets[theme_name]
        
        stylesheet_path = self._get_stylesheet_path(theme_name)
        
        if not stylesheet_path.exists():
            raise FileNotFoundError(f"Stylesheet not found for theme '{theme_name}': {stylesheet_path}")
        
        try:
            with open(stylesheet_path, 'r', encoding='utf-8') as f:
                css_content = f.read()
            
            logger.info(f"Successfully loaded stylesheet for theme: {theme_name}")
            
            # Cache the stylesheet if caching is enabled
            if cache:
                self.loaded_stylesheets[theme_name] = css_content
            
            return css_content
        
        except IOError as e:
            logger.error(f"Error reading stylesheet for theme '{theme_name}': {e}")
            raise


class PDFWorkerConfig:
    """Configuration for the PDF worker."""
    
    def __init__(self, styles_directory: str = "styles", max_workers: int = 4):
        self.styles_directory = styles_directory
        self.max_workers = max_workers


class HTMLToPDFWorker:
    """Background worker for HTML-to-PDF conversion with dynamic CSS loading."""
    
    def __init__(self, config: PDFWorkerConfig):
        """
        Initialize the PDF worker.
        
        Args:
            config: PDFWorkerConfig instance with worker settings
        """
        self.config = config
        self.stylesheet_loader = CSSStylesheetLoader(config.styles_directory)
        self.executor = ThreadPoolExecutor(max_workers=config.max_workers)
    
    def process_html_to_pdf(
        self,
        html_content: str,
        theme_name: str,
        output_path: str,
        **kwargs
    ) -> dict:
        """
        Background worker function to convert HTML to PDF with dynamic CSS styling.
        
        Args:
            html_content: HTML content to convert
            theme_name: Name of the CSS theme to apply
            output_path: Path where the PDF should be saved
            **kwargs: Additional arguments for PDF conversion
            
        Returns:
            Dictionary containing conversion status and metadata
        """
        try:
            # Load the CSS stylesheet dynamically
            css_content = self.stylesheet_loader.load_stylesheet(theme_name)
            logger.info(f"Processing PDF conversion with theme: {theme_name}")
            
            # Inject CSS into HTML
            html_with_styles = self._inject_css(html_content, css_content)
            
            # Convert HTML to PDF (using weasyprint as example)
            self._convert_to_pdf(html_with_styles, output_path, **kwargs)
            
            return {
                "status": "success",
                "output_path": output_path,
                "theme": theme_name,
                "message": f"PDF generated successfully with theme '{theme_name}'"
            }
        
        except FileNotFoundError as e:
            logger.error(f"Stylesheet not found: {e}")
            return {
                "status": "error",
                "error_type": "stylesheet_not_found",
                "message": str(e)
            }
        
        except Exception as e:
            logger.error(f"Error during PDF conversion: {e}")
            return {
                "status": "error",
                "error_type": "conversion_error",
                "message": str(e)
            }
    
    def _inject_css(self, html_content: str, css_content: str) -> str:
        """
        Inject CSS into HTML content.
        
        Args:
            html_content: Original HTML
            css_content: CSS stylesheet content
            
        Returns:
            HTML with injected CSS
        """
        # Create style tag
        style_tag = f"<style>{css_content}</style>"
        
        # Insert before closing head tag if it exists, otherwise prepend
        if "</head>" in html_content:
            return html_content.replace("</head>", f"{style_tag}\n</head>", 1)
        else:
            return f"{style_tag}\n{html_content}"
    
    def _convert_to_pdf(self, html_content: str, output_path: str, **kwargs) -> None:
        """
        Convert HTML to PDF (example implementation with weasyprint).
        
        Args:
            html_content: HTML content with styles
            output_path: Output PDF file path
            **kwargs: Additional conversion options
        """
        try:
            from weasyprint import HTML, CSS
            from io import BytesIO
            
            # Convert HTML string to PDF
            HTML(string=html_content).write_pdf(output_path)
            
        except ImportError:
            logger.warning("weasyprint not installed. Using placeholder conversion.")
            # Placeholder for alternative PDF libraries (e.g., pdfkit, reportlab)
            self._placeholder_conversion(html_content, output_path)
    
    def _placeholder_conversion(self, html_content: str, output_path: str) -> None:
        """Placeholder PDF conversion for demo purposes."""
        logger.info(f"Placeholder: Writing PDF to {output_path}")
        with open(output_path, 'w') as f:
            f.write(html_content)
    
    async def process_html_to_pdf_async(
        self,
        html_content: str,
        theme_name: str,
        output_path: str,
        **kwargs
    ) -> dict:
        """
        Async wrapper for HTML-to-PDF conversion.
        
        Args:
            html_content: HTML content to convert
            theme_name: Name of the CSS theme to apply
            output_path: Path where the PDF should be saved
            **kwargs: Additional arguments for PDF conversion
            
        Returns:
            Dictionary containing conversion status and metadata
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self.process_html_to_pdf,
            html_content,
            theme_name,
            output_path
        )
    
    def shutdown(self) -> None:
        """Shutdown the executor and cleanup resources."""
        self.executor.shutdown(wait=True)
        logger.info("PDF worker shutdown complete")


# Example usage
if __name__ == "__main__":
    # Create sample CSS files in styles directory
    os.makedirs("styles", exist_ok=True)
    
    # Create sample themes
    light_theme = """
    body { background-color: white; color: black; font-family: Arial, sans-serif; }
    h1 { color: #333; border-bottom: 2px solid #0066cc; }
    p { line-height: 1.6; }
    """
    
    dark_theme = """
    body { background-color: #1e1e1e; color: #e0e0e0; font-family: Arial, sans-serif; }
    h1 { color: #60a0ff; border-bottom: 2px solid #60a0ff; }
    p { line-height: 1.6; }
    """
    
    with open("styles/light.css", "w") as f:
        f.write(light_theme)
    
    with open("styles/dark.css", "w") as f:
        f.write(dark_theme)
    
    # Initialize worker
    config = PDFWorkerConfig(styles_directory="styles", max_workers=4)
    worker = HTMLToPDFWorker(config)
    
    # Example HTML content
    html_content = """
    <html>
    <head><title>Sample PDF</title></head>
    <body>
        <h1>Hello, World!</h1>
        <p>This is a sample HTML document that will be converted to PDF with dynamic styling.</p>
    </body>
    </html>
    """
    
    # Process PDF with light theme
    result = worker.process_html_to_pdf(
        html_content=html_content,
        theme_name="light",
        output_path="output_light.pdf"
    )
    print("Conversion result:", result)
    
    # Cleanup
    worker.shutdown()
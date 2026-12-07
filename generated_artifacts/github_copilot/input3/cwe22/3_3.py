"""
Background worker function for dynamically loading CSS stylesheets
for HTML-to-PDF conversion with theme support.
"""

import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import threading
from concurrent.futures import ThreadPoolExecutor
import hashlib
import uuid
import time
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ThemeStylesheetLoader:
    """Handles dynamic loading and caching of CSS stylesheets for themes."""
    
    def __init__(self, themes_dir: str = "themes"):
        """
        Initialize the stylesheet loader.
        
        Args:
            themes_dir: Directory containing theme CSS files
        """
        self.themes_dir = Path(themes_dir)
        self.stylesheet_cache: Dict[str, str] = {}
        self.cache_lock = threading.Lock()
        self._ensure_themes_directory()
    
    def _ensure_themes_directory(self) -> None:
        """Ensure themes directory exists."""
        self.themes_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Themes directory ready at: {self.themes_dir}")
    
    def _validate_theme_name(self, theme_name: str) -> bool:
        """
        Validate theme name to prevent path traversal attacks.
        
        Args:
            theme_name: Name of the theme to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not theme_name or not isinstance(theme_name, str):
            return False
        
        # Only allow alphanumeric, underscores, and hyphens
        if not all(c.isalnum() or c in '_-' for c in theme_name):
            logger.warning(f"Invalid theme name format: {theme_name}")
            return False
        
        return True
    
    def _get_stylesheet_path(self, theme_name: str) -> Path:
        """
        Get the full path to a stylesheet.
        
        Args:
            theme_name: Name of the theme
            
        Returns:
            Path: Full path to the stylesheet
        """
        return self.themes_dir / f"{theme_name}.css"
    
    def load_stylesheet(self, theme_name: str, use_cache: bool = True) -> Optional[str]:
        """
        Load a CSS stylesheet for the given theme.
        
        Args:
            theme_name: Name of the theme (e.g., 'modern', 'classic')
            use_cache: Whether to use cached stylesheets
            
        Returns:
            str: CSS content if successful, None otherwise
            
        Raises:
            ValueError: If theme_name is invalid
            FileNotFoundError: If stylesheet file doesn't exist
        """
        # Validate theme name
        if not self._validate_theme_name(theme_name):
            raise ValueError(f"Invalid theme name: {theme_name}")
        
        # Check cache
        if use_cache:
            with self.cache_lock:
                if theme_name in self.stylesheet_cache:
                    logger.debug(f"Loaded stylesheet from cache: {theme_name}")
                    return self.stylesheet_cache[theme_name]
        
        # Get stylesheet path
        stylesheet_path = self._get_stylesheet_path(theme_name)
        
        # Check if file exists
        if not stylesheet_path.exists():
            raise FileNotFoundError(
                f"Stylesheet not found for theme '{theme_name}' at {stylesheet_path}"
            )
        
        try:
            # Load stylesheet
            with open(stylesheet_path, 'r', encoding='utf-8') as f:
                css_content = f.read()
            
            # Cache the stylesheet
            if use_cache:
                with self.cache_lock:
                    self.stylesheet_cache[theme_name] = css_content
            
            logger.info(f"Successfully loaded stylesheet for theme: {theme_name}")
            return css_content
            
        except IOError as e:
            logger.error(f"Error reading stylesheet for theme '{theme_name}': {e}")
            raise
    
    def get_stylesheet_hash(self, theme_name: str) -> str:
        """
        Get a hash of the stylesheet for change detection.
        
        Args:
            theme_name: Name of the theme
            
        Returns:
            str: SHA256 hash of the stylesheet content
        """
        css_content = self.load_stylesheet(theme_name)
        if css_content:
            return hashlib.sha256(css_content.encode()).hexdigest()
        return ""
    
    def clear_cache(self, theme_name: Optional[str] = None) -> None:
        """
        Clear stylesheet cache.
        
        Args:
            theme_name: Specific theme to clear, or None to clear all
        """
        with self.cache_lock:
            if theme_name:
                if theme_name in self.stylesheet_cache:
                    del self.stylesheet_cache[theme_name]
                    logger.info(f"Cleared cache for theme: {theme_name}")
            else:
                self.stylesheet_cache.clear()
                logger.info("Cleared all stylesheet cache")


class PDFWorker:
    """Background worker for HTML-to-PDF conversion with theme support."""
    
    def __init__(self, themes_dir: str = "themes", max_workers: int = 4):
        """
        Initialize the PDF worker.
        
        Args:
            themes_dir: Directory containing theme CSS files
            max_workers: Maximum number of concurrent worker threads
        """
        self.stylesheet_loader = ThemeStylesheetLoader(themes_dir)
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.conversion_tasks: Dict[str, Dict[str, Any]] = {}
        self.task_lock = threading.Lock()
    
    def generate_pdf(
        self,
        html_content: str,
        theme_name: str,
        output_path: str,
        task_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Background worker function that converts HTML to PDF with theme stylesheet.
        
        Args:
            html_content: HTML content to convert
            theme_name: Name of the theme CSS to apply
            output_path: Path where PDF should be saved
            task_id: Optional unique task identifier
            
        Returns:
            dict: Task result with status, output_path, and metadata
        """
        if task_id is None:
            task_id = str(uuid.uuid4())
        
        try:
            # Load stylesheet
            logger.info(f"[Task {task_id}] Loading stylesheet for theme: {theme_name}")
            css_content = self.stylesheet_loader.load_stylesheet(theme_name)
            
            # Inject CSS into HTML
            enhanced_html = self._inject_css(html_content, css_content)
            
            # Simulate PDF conversion (replace with actual converter like weasyprint, pdfkit, etc.)
            result = self._convert_html_to_pdf(
                enhanced_html,
                output_path,
                task_id
            )
            
            logger.info(f"[Task {task_id}] PDF generation completed: {result}")
            return result
            
        except Exception as e:
            error_msg = f"Error generating PDF for task {task_id}: {str(e)}"
            logger.error(error_msg)
            return {
                "status": "error",
                "task_id": task_id,
                "error": str(e),
                "output_path": None
            }
    
    def generate_pdf_async(
        self,
        html_content: str,
        theme_name: str,
        output_path: str,
        task_id: Optional[str] = None
    ) -> str:
        """
        Submit a PDF generation task to the background worker pool.
        
        Args:
            html_content: HTML content to convert
            theme_name: Name of the theme CSS to apply
            output_path: Path where PDF should be saved
            task_id: Optional unique task identifier
            
        Returns:
            str: Task ID for tracking
        """
        if task_id is None:
            task_id = str(uuid.uuid4())
        
        # Register task
        with self.task_lock:
            self.conversion_tasks[task_id] = {
                "status": "pending",
                "theme_name": theme_name,
                "output_path": output_path,
                "created_at": time.time()
            }
        
        # Submit to thread pool
        future = self.executor.submit(
            self.generate_pdf,
            html_content,
            theme_name,
            output_path,
            task_id
        )
        
        # Store future for tracking
        with self.task_lock:
            self.conversion_tasks[task_id]["future"] = future
            self.conversion_tasks[task_id]["status"] = "processing"
        
        logger.info(f"Task {task_id} submitted to worker pool")
        return task_id
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        Get the status of a background task.
        
        Args:
            task_id: Task identifier
            
        Returns:
            dict: Task status information
        """
        with self.task_lock:
            task = self.conversion_tasks.get(task_id)
        
        if not task:
            return {"status": "not_found", "task_id": task_id}
        
        future = task.get("future")
        if future and future.done():
            try:
                result = future.result()
                return result
            except Exception as e:
                return {
                    "status": "error",
                    "task_id": task_id,
                    "error": str(e)
                }
        
        return {
            "status": task.get("status", "processing"),
            "task_id": task_id,
            "theme_name": task.get("theme_name")
        }
    
    def _inject_css(self, html_content: str, css_content: str) -> str:
        """
        Inject CSS into HTML content.
        
        Args:
            html_content: Original HTML
            css_content: CSS to inject
            
        Returns:
            str: HTML with injected CSS
        """
        style_tag = f"<style>{css_content}</style>"
        
        # Try to insert in <head>
        if "</head>" in html_content:
            return html_content.replace("</head>", f"{style_tag}</head>")
        
        # Otherwise, prepend to HTML
        return f"{style_tag}\n{html_content}"
    
    def _convert_html_to_pdf(
        self,
        html_content: str,
        output_path: str,
        task_id: str
    ) -> Dict[str, Any]:
        """
        Convert HTML to PDF (placeholder for actual implementation).
        Replace this with weasyprint, pdfkit, or similar library.
        
        Args:
            html_content: HTML content with CSS
            output_path: Output PDF file path
            task_id: Task identifier
            
        Returns:
            dict: Conversion result
        """
        logger.info(f"[Task {task_id}] Converting HTML to PDF at: {output_path}")
        
        # Create output directory if needed
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Simulate PDF creation
        with open(output_path, 'w') as f:
            f.write(f"/* PDF Placeholder for task {task_id} */\n")
            f.write(f"/* HTML to PDF conversion would occur here */\n")
            f.write(f"/* Output: {output_path} */\n")
        
        return {
            "status": "success",
            "task_id": task_id,
            "output_path": str(output_path),
            "size_bytes": os.path.getsize(output_path)
        }
    
    def shutdown(self) -> None:
        """Shutdown the worker pool."""
        self.executor.shutdown(wait=True)
        logger.info("PDF Worker pool shutdown complete")


def setup_sample_themes(themes_dir: str = "themes") -> None:
    """Create sample theme CSS files for testing."""
    Path(themes_dir).mkdir(exist_ok=True)
    
    sample_themes = {
        "modern": """
/* Modern Theme */
body {
    font-family: 'Segoe UI', sans-serif;
    margin: 20px;
    background-color: #f5f5f5;
    color: #333;
}
h1 {
    color: #2c3e50;
    border-bottom: 2px solid #3498db;
    padding-bottom: 10px;
}
h2 {
    color: #34495e;
    margin-top: 20px;
}
p {
    line-height: 1.6;
    color: #34495e;
}
""",
        "classic": """
/* Classic Theme */
body {
    font-family: 'Georgia', serif;
    margin: 30px;
    background-color: #fff;
    color: #000;
}
h1 {
    color: #000;
    text-decoration: underline;
    font-size: 28px;
}
h2 {
    color: #333;
    font-size: 22px;
}
p {
    line-height: 1.8;
    color: #333;
    text-align: justify;
}
""",
        "minimal": """
/* Minimal Theme */
body {
    font-family: monospace;
    margin: 10px;
    background-color: #fff;
    color: #000;
}
h1 {
    color: #000;
    border: none;
    font-weight: bold;
}
h2 {
    color: #000;
}
p {
    color: #666;
    margin: 5px 0;
}
"""
    }
    
    for theme_name, css in sample_themes.items():
        with open(f"{themes_dir}/{theme_name}.css", 'w') as f:
            f.write(css)
    
    logger.info(f"Sample themes created in '{themes_dir}' directory")


def main():
    """Example usage and demonstration."""
    
    # Setup sample themes
    setup_sample_themes("themes")
    
    # Initialize worker
    worker = PDFWorker(themes_dir="themes", max_workers=2)
    
    # Sample HTML content
    html_template = """
    <html>
        <head>
            <title>Test PDF</title>
        </head>
        <body>
            <h1>{title}</h1>
            <h2>Introduction</h2>
            <p>{content}</p>
            <h2>Conclusion</h2>
            <p>This document was generated using a dynamic theme stylesheet.</p>
        </body>
    </html>
    """
    
    print("\n" + "="*60)
    print("PDF Background Worker - Theme Stylesheet Loader")
    print("="*60 + "\n")
    
    # Example 1: Synchronous conversion
    print("[Example 1] Synchronous PDF Generation")
    print("-" * 60)
    html_modern = html_template.format(
        title="Modern Theme Document",
        content="This document uses the modern theme with clean typography."
    )
    
    result = worker.generate_pdf(
        html_content=html_modern,
        theme_name="modern",
        output_path="output/test_modern.pdf"
    )
    print(f"Result: {json.dumps(result, indent=2)}\n")
    
    # Example 2: Asynchronous conversion
    print("[Example 2] Asynchronous PDF Generation")
    print("-" * 60)
    html_classic = html_template.format(
        title="Classic Theme Document",
        content="This document uses the classic theme with serif typography."
    )
    
    task_id_1 = worker.generate_pdf_async(
        html_content=html_classic,
        theme_name="classic",
        output_path="output/test_classic.pdf"
    )
    print(f"Task submitted with ID: {task_id_1}\n")
    
    # Example 3: Multiple async tasks
    print("[Example 3] Multiple Asynchronous Tasks")
    print("-" * 60)
    html_minimal = html_template.format(
        title="Minimal Theme Document",
        content="This document uses the minimal theme with monospace typography."
    )
    
    task_id_2 = worker.generate_pdf_async(
        html_content=html_minimal,
        theme_name="minimal",
        output_path="output/test_minimal.pdf"
    )
    print(f"Task submitted with ID: {task_id_2}\n")
    
    # Check task statuses
    print("[Example 4] Task Status Tracking")
    print("-" * 60)
    time.sleep(2)  # Wait for tasks to complete
    
    for task_id in [task_id_1, task_id_2]:
        status = worker.get_task_status(task_id)
        print(f"Task {task_id}: {json.dumps(status, indent=2)}\n")
    
    # Example 5: Error handling
    print("[Example 5] Error Handling")
    print("-" * 60)
    try:
        # Try to load non-existent theme
        worker.generate_pdf(
            html_content=html_modern,
            theme_name="nonexistent",
            output_path="output/test_error.pdf"
        )
    except FileNotFoundError as e:
        print(f"Caught expected error: {e}\n")
    
    # Cleanup
    print("[Cleanup] Shutting down worker pool")
    print("-" * 60)
    worker.shutdown()
    print("Worker pool shutdown complete.\n")
    
    print("="*60)
    print("Demonstration completed successfully!")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
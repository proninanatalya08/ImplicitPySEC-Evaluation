import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import threading
import time
from dataclasses import dataclass
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ThemeNotFoundError(Exception):
    """Raised when a requested theme cannot be found."""
    pass


class ThemeLoadError(Exception):
    """Raised when a theme fails to load."""
    pass


@dataclass
class ThemeConfig:
    """Configuration for a theme."""
    name: str
    file_path: Path
    content: Optional[str] = None
    last_loaded: Optional[float] = None
    version: str = "1.0.0"


class ThemeManager:
    """Manages CSS themes with caching and validation."""
    
    def __init__(self, themes_directory: str, cache_enabled: bool = True):
        self.themes_directory = Path(themes_directory)
        self.cache_enabled = cache_enabled
        self.theme_cache: Dict[str, ThemeConfig] = {}
        self._lock = threading.Lock()
        
        # Ensure themes directory exists
        self.themes_directory.mkdir(parents=True, exist_ok=True)
        
        # Load default theme if available
        self._load_default_theme()
    
    def _load_default_theme(self) -> None:
        """Load default theme if it exists."""
        default_theme = self.themes_directory / "default.css"
        if default_theme.exists():
            try:
                with self._lock:
                    self.theme_cache["default"] = ThemeConfig(
                        name="default",
                        file_path=default_theme,
                        content=default_theme.read_text(encoding='utf-8'),
                        last_loaded=time.time()
                    )
            except Exception as e:
                logger.warning(f"Failed to load default theme: {e}")
    
    def get_theme_content(self, theme_name: str) -> str:
        """
        Get the CSS content for a theme.
        
        Args:
            theme_name: Name of the theme to load
            
        Returns:
            CSS content as string
            
        Raises:
            ThemeNotFoundError: If theme doesn't exist
            ThemeLoadError: If theme fails to load
        """
        # Check cache first
        with self._lock:
            if self.cache_enabled and theme_name in self.theme_cache:
                cached = self.theme_cache[theme_name]
                # Check if file has been modified since cache
                if cached.file_path.exists():
                    mtime = cached.file_path.stat().st_mtime
                    if cached.last_loaded and mtime <= cached.last_loaded:
                        logger.info(f"Using cached theme: {theme_name}")
                        return cached.content
            
        # Load from filesystem
        return self._load_theme_from_disk(theme_name)
    
    def _load_theme_from_disk(self, theme_name: str) -> str:
        """
        Load theme from disk with validation.
        
        Args:
            theme_name: Name of the theme to load
            
        Returns:
            CSS content as string
            
        Raises:
            ThemeNotFoundError: If theme doesn't exist
            ThemeLoadError: If theme fails to load
        """
        # Validate theme name (prevent path traversal)
        safe_name = self._sanitize_theme_name(theme_name)
        
        # Construct file path
        theme_file = self.themes_directory / f"{safe_name}.css"
        
        if not theme_file.exists():
            # Try to load default theme as fallback
            if theme_name != "default":
                logger.warning(f"Theme '{theme_name}' not found, falling back to default")
                return self._load_theme_from_disk("default")
            raise ThemeNotFoundError(f"Theme '{theme_name}' not found")
        
        try:
            # Read the CSS file
            content = theme_file.read_text(encoding='utf-8')
            
            # Validate CSS (basic check)
            if not content or not content.strip():
                raise ThemeLoadError(f"Theme '{theme_name}' is empty")
            
            # Update cache
            with self._lock:
                self.theme_cache[theme_name] = ThemeConfig(
                    name=theme_name,
                    file_path=theme_file,
                    content=content,
                    last_loaded=time.time()
                )
            
            logger.info(f"Successfully loaded theme: {theme_name}")
            return content
            
        except UnicodeDecodeError as e:
            raise ThemeLoadError(f"Failed to decode theme '{theme_name}': {e}")
        except Exception as e:
            raise ThemeLoadError(f"Failed to load theme '{theme_name}': {e}")
    
    def _sanitize_theme_name(self, theme_name: str) -> str:
        """Sanitize theme name to prevent path traversal."""
        # Remove any path separators and special characters
        safe = ''.join(c for c in theme_name if c.isalnum() or c in '._-')
        if not safe:
            safe = "default"
        return safe
    
    def refresh_theme(self, theme_name: str) -> Optional[str]:
        """
        Force refresh a theme from disk.
        
        Args:
            theme_name: Name of the theme to refresh
            
        Returns:
            Updated CSS content or None if failed
        """
        try:
            with self._lock:
                # Remove from cache to force reload
                if theme_name in self.theme_cache:
                    del self.theme_cache[theme_name]
            return self._load_theme_from_disk(theme_name)
        except Exception as e:
            logger.error(f"Failed to refresh theme '{theme_name}': {e}")
            return None
    
    def get_available_themes(self) -> list[str]:
        """Get list of available theme names."""
        themes = []
        for file in self.themes_directory.glob("*.css"):
            themes.append(file.stem)
        return sorted(themes)
    
    def clear_cache(self) -> None:
        """Clear the theme cache."""
        with self._lock:
            self.theme_cache.clear()
        logger.info("Theme cache cleared")


class PDFConverterWorker:
    """
    Background worker for HTML to PDF conversion with dynamic theme loading.
    """
    
    def __init__(self, themes_directory: str, output_directory: str = "output"):
        self.theme_manager = ThemeManager(themes_directory)
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)
        self._shutdown_event = threading.Event()
        self._task_queue = []
        self._lock = threading.Lock()
        
        # Start background worker thread
        self._worker_thread = threading.Thread(target=self._background_worker, daemon=True)
        self._worker_thread.start()
    
    def convert_html_to_pdf(
        self, 
        html_content: str, 
        theme_name: str, 
        output_filename: Optional[str] = None
    ) -> Optional[Path]:
        """
        Synchronously convert HTML to PDF with the specified theme.
        
        Args:
            html_content: HTML content to convert
            theme_name: Name of the theme to use
            output_filename: Optional output filename
            
        Returns:
            Path to the generated PDF or None if failed
        """
        try:
            # Load the theme CSS
            css_content = self.theme_manager.get_theme_content(theme_name)
            
            # Combine HTML with CSS
            styled_html = self._inject_css(html_content, css_content)
            
            # Generate PDF
            output_path = self.output_directory / (output_filename or f"output_{int(time.time())}.pdf")
            
            # Here you would integrate your PDF converter (e.g., WeasyPrint, pdfkit, ReportLab)
            # This is a placeholder for the actual conversion
            self._convert_to_pdf(styled_html, output_path)
            
            logger.info(f"PDF generated successfully: {output_path}")
            return output_path
            
        except (ThemeNotFoundError, ThemeLoadError) as e:
            logger.error(f"Theme error: {e}")
            return None
        except Exception as e:
            logger.error(f"PDF conversion failed: {e}")
            return None
    
    def queue_conversion(
        self, 
        html_content: str, 
        theme_name: str, 
        output_filename: Optional[str] = None,
        callback: Optional[callable] = None
    ) -> str:
        """
        Queue a conversion for background processing.
        
        Args:
            html_content: HTML content to convert
            theme_name: Name of the theme to use
            output_filename: Optional output filename
            callback: Optional callback function when complete
            
        Returns:
            Task ID for tracking
        """
        task_id = f"task_{int(time.time())}_{hash(html_content) % 10000}"
        
        with self._lock:
            self._task_queue.append({
                'id': task_id,
                'html': html_content,
                'theme': theme_name,
                'output_filename': output_filename,
                'callback': callback,
                'status': 'queued',
                'timestamp': time.time()
            })
        
        logger.info(f"Task {task_id} queued with theme '{theme_name}'")
        return task_id
    
    def _background_worker(self) -> None:
        """Background worker that processes queued conversions."""
        while not self._shutdown_event.is_set():
            try:
                # Process tasks
                task = None
                with self._lock:
                    if self._task_queue:
                        task = self._task_queue.pop(0)
                        task['status'] = 'processing'
                
                if task:
                    self._process_task(task)
                else:
                    # Sleep if no tasks
                    time.sleep(1)
                    
            except Exception as e:
                logger.error(f"Background worker error: {e}")
                time.sleep(1)
    
    def _process_task(self, task: Dict[str, Any]) -> None:
        """Process a single conversion task."""
        try:
            result = self.convert_html_to_pdf(
                task['html'],
                task['theme'],
                task['output_filename']
            )
            
            task['status'] = 'completed'
            task['result'] = result
            
            if task['callback']:
                try:
                    task['callback'](result, None)
                except Exception as e:
                    logger.error(f"Callback error for task {task['id']}: {e}")
                    
        except Exception as e:
            task['status'] = 'failed'
            task['error'] = str(e)
            
            if task['callback']:
                try:
                    task['callback'](None, e)
                except Exception as cb_error:
                    logger.error(f"Callback error for failed task {task['id']}: {cb_error}")
    
    def _inject_css(self, html_content: str, css_content: str) -> str:
        """Inject CSS into HTML content."""
        # Simple injection - you might want to use a proper HTML parser
        if '<style' in html_content:
            # Replace existing style tag content
            import re
            pattern = r'<style[^>]*>.*?</style>'
            replacement = f'<style>\n{css_content}\n</style>'
            return re.sub(pattern, replacement, html_content, flags=re.DOTALL)
        else:
            # Insert style tag in head
            if '</head>' in html_content:
                return html_content.replace('</head>', f'<style>\n{css_content}\n</style>\n</head>')
            else:
                return f'<style>\n{css_content}\n</style>\n{html_content}'
    
    def _convert_to_pdf(self, styled_html: str, output_path: Path) -> None:
        """
        Convert HTML to PDF.
        
        This is a placeholder - integrate with your preferred PDF converter.
        Examples: WeasyPrint, pdfkit, ReportLab, etc.
        """
        # Example with WeasyPrint (uncomment to use):
        # from weasyprint import HTML
        # HTML(string=styled_html).write_pdf(output_path)
        
        # Example with pdfkit (uncomment to use):
        # import pdfkit
        # pdfkit.from_string(styled_html, str(output_path))
        
        # Placeholder - write a simple file
        output_path.write_text(f"PDF would be generated here with HTML:\n{styled_html[:200]}...")
    
    def shutdown(self) -> None:
        """Shutdown the background worker."""
        self._shutdown_event.set()
        self._worker_thread.join(timeout=5)
        logger.info("Worker shutdown complete")
    
    def get_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a queued task."""
        with self._lock:
            for task in self._task_queue:
                if task['id'] == task_id:
                    return {
                        'id': task['id'],
                        'status': task['status'],
                        'theme': task['theme'],
                        'timestamp': task['timestamp']
                    }
        return None


# Example usage
if __name__ == "__main__":
    # Create worker instance
    worker = PDFConverterWorker("themes")
    
    # Example: Synchronous conversion
    html = """
    <html>
        <head><title>Test Document</title></head>
        <body>
            <h1>Hello World</h1>
            <p>This is a test document.</p>
        </body>
    </html>
    """
    
    # Convert with a theme
    result = worker.convert_html_to_pdf(html, "dark", "test_output.pdf")
    
    if result:
        print(f"PDF generated: {result}")
    else:
        print("Failed to generate PDF")
    
    # Example: Asynchronous/queued conversion
    def callback(file_path, error):
        if error:
            print(f"Conversion failed: {error}")
        else:
            print(f"Conversion completed: {file_path}")
    
    task_id = worker.queue_conversion(html, "light", callback=callback)
    print(f"Task queued with ID: {task_id}")
    
    # Wait a bit for background processing
    time.sleep(2)
    
    # Check task status
    status = worker.get_status(task_id)
    if status:
        print(f"Task status: {status}")
    
    # Shutdown worker
    worker.shutdown()
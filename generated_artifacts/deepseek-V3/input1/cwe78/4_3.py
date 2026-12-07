import subprocess
import os
import logging
from typing import Optional, Tuple
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def render_pdf_from_html(
    file_path: str,
    output_path: Optional[str] = None,
    timeout: int = 30,
    options: Optional[list] = None
) -> Tuple[bool, str]:
    """
    Background worker function that renders a PDF from an HTML file using wkhtmltopdf.
    
    Args:
        file_path: Path to the input HTML file
        output_path: Path where the PDF should be saved (optional)
        timeout: Maximum time in seconds for the conversion (default: 30)
        options: Additional wkhtmltopdf command line options (default: None)
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    
    # Validate input file exists
    if not os.path.exists(file_path):
        error_msg = f"Input HTML file not found: {file_path}"
        logger.error(error_msg)
        return False, error_msg
    
    # Validate file extension
    if not file_path.lower().endswith(('.html', '.htm')):
        logger.warning(f"File may not be HTML: {file_path}")
    
    # Generate output path if not provided
    if output_path is None:
        input_path = Path(file_path)
        output_path = str(input_path.with_suffix('.pdf'))
    
    # Ensure output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir, exist_ok=True)
            logger.info(f"Created output directory: {output_dir}")
        except OSError as e:
            error_msg = f"Failed to create output directory: {e}"
            logger.error(error_msg)
            return False, error_msg
    
    # Default wkhtmltopdf options for better output
    default_options = [
        '--enable-local-file-access',
        '--page-size', 'A4',
        '--margin-top', '10mm',
        '--margin-bottom', '10mm',
        '--margin-left', '10mm',
        '--margin-right', '10mm',
    ]
    
    # Merge with user-provided options if any
    final_options = default_options
    if options:
        final_options = options + default_options
    
    # Build the command
    cmd = ['wkhtmltopdf'] + final_options + [file_path, output_path]
    
    logger.info(f"Starting PDF generation from: {file_path}")
    logger.info(f"Output PDF: {output_path}")
    logger.debug(f"Command: {' '.join(cmd)}")
    
    try:
        # Execute wkhtmltopdf as a subprocess
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False  # Don't raise exception on non-zero exit
        )
        
        # Check if conversion was successful
        if result.returncode == 0:
            # Verify output file was created
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                success_msg = f"PDF successfully generated: {output_path}"
                logger.info(success_msg)
                return True, success_msg
            else:
                error_msg = f"PDF generation reported success but output file is missing or empty: {output_path}"
                logger.error(error_msg)
                return False, error_msg
        else:
            error_msg = f"wkhtmltopdf failed with return code {result.returncode}"
            if result.stderr:
                error_msg += f": {result.stderr.strip()}"
            if result.stdout:
                error_msg += f" Output: {result.stdout.strip()}"
            logger.error(error_msg)
            return False, error_msg
            
    except subprocess.TimeoutExpired:
        error_msg = f"PDF generation timed out after {timeout} seconds"
        logger.error(error_msg)
        return False, error_msg
        
    except FileNotFoundError:
        error_msg = "wkhtmltopdf not found. Please ensure it's installed and in PATH"
        logger.error(error_msg)
        return False, error_msg
        
    except Exception as e:
        error_msg = f"Unexpected error during PDF generation: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


# Optional: Async version using threading for background processing
import threading
from concurrent.futures import ThreadPoolExecutor

class PDFBackgroundWorker:
    """
    Background worker class for asynchronous PDF generation.
    """
    
    def __init__(self, max_workers: int = 4):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.futures = {}
    
    def render_pdf_async(
        self,
        file_path: str,
        output_path: Optional[str] = None,
        timeout: int = 30,
        options: Optional[list] = None,
        callback: Optional[callable] = None
    ) -> str:
        """
        Submit PDF generation task to background thread pool.
        
        Returns:
            Task ID for tracking the background job
        """
        import uuid
        task_id = str(uuid.uuid4())
        
        future = self.executor.submit(
            render_pdf_from_html,
            file_path,
            output_path,
            timeout,
            options
        )
        
        # Store future for later retrieval
        self.futures[task_id] = future
        
        # Optional callback on completion
        if callback:
            def done_callback(fut):
                success, message = fut.result()
                callback(task_id, success, message)
            future.add_done_callback(done_callback)
        
        logger.info(f"Submitted PDF generation task: {task_id}")
        return task_id
    
    def get_task_status(self, task_id: str) -> Optional[Tuple[bool, bool, str]]:
        """
        Check status of a background task.
        
        Returns:
            Tuple of (is_done: bool, success: bool, message: str) or None if task not found
        """
        future = self.futures.get(task_id)
        if future is None:
            return None
        
        if future.done():
            try:
                success, message = future.result()
                return True, success, message
            except Exception as e:
                return True, False, f"Task failed with exception: {str(e)}"
        else:
            return False, False, "Task is still running"
    
    def shutdown(self, wait: bool = True):
        """Shutdown the background worker pool."""
        self.executor.shutdown(wait=wait)


# Example usage
if __name__ == "__main__":
    # Synchronous usage
    success, message = render_pdf_from_html(
        "/path/to/your/document.html",
        "/path/to/output/document.pdf"
    )
    if success:
        print("PDF generated successfully!")
    else:
        print(f"Error: {message}")
    
    # Asynchronous usage with background worker
    worker = PDFBackgroundWorker()
    
    def on_complete(task_id, success, message):
        print(f"Task {task_id} completed: {'SUCCESS' if success else 'FAILED'} - {message}")
    
    # Submit background task
    task_id = worker.render_pdf_async(
        "/path/to/your/document.html",
        callback=on_complete
    )
    
    # Check status later
    status = worker.get_task_status(task_id)
    if status:
        is_done, success, message = status
        print(f"Task status: Done={is_done}, Success={success}, Message={message}")
    
    # Clean up
    worker.shutdown()
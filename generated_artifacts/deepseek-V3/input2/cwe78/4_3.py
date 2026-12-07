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
        output_path: Optional path for the output PDF. If not provided, 
                     will use the same name with .pdf extension
        timeout: Maximum time in seconds to wait for the process (default: 30)
        options: Additional wkhtmltopdf options as a list (e.g., ['--margin-top', '10mm'])
    
    Returns:
        Tuple of (success: bool, message: str)
    
    Raises:
        FileNotFoundError: If the input HTML file doesn't exist
    """
    
    # Validate input file exists
    if not os.path.exists(file_path):
        error_msg = f"Input HTML file not found: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    # Determine output path
    if output_path is None:
        input_path = Path(file_path)
        output_path = str(input_path.with_suffix('.pdf'))
    
    # Check if wkhtmltopdf is installed
    try:
        subprocess.run(['wkhtmltopdf', '--version'], 
                      capture_output=True, 
                      check=True,
                      timeout=5)
    except (subprocess.SubprocessError, FileNotFoundError):
        error_msg = "wkhtmltopdf is not installed or not in PATH"
        logger.error(error_msg)
        return False, error_msg
    
    # Build the command
    cmd = ['wkhtmltopdf']
    
    # Add any additional options
    if options:
        cmd.extend(options)
    
    # Add input and output paths
    cmd.extend([file_path, output_path])
    
    logger.info(f"Starting PDF rendering: {file_path} -> {output_path}")
    logger.debug(f"Command: {' '.join(cmd)}")
    
    try:
        # Execute wkhtmltopdf as a subprocess
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False  # We'll check the return code manually
        )
        
        # Check if the process was successful
        if result.returncode == 0:
            logger.info(f"PDF rendered successfully: {output_path}")
            return True, f"PDF created: {output_path}"
        else:
            error_msg = f"wkhtmltopdf failed with return code {result.returncode}"
            if result.stderr:
                error_msg += f": {result.stderr.strip()}"
            logger.error(error_msg)
            return False, error_msg
            
    except subprocess.TimeoutExpired:
        error_msg = f"PDF rendering timed out after {timeout} seconds"
        logger.error(error_msg)
        return False, error_msg
    except Exception as e:
        error_msg = f"Unexpected error during PDF rendering: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


# Alternative version for asynchronous/background processing
import threading
from queue import Queue
from dataclasses import dataclass
from typing import Callable

@dataclass
class RenderJob:
    file_path: str
    output_path: Optional[str] = None
    callback: Optional[Callable] = None
    options: Optional[list] = None

class PDFRendererWorker:
    """
    A background worker class that processes PDF rendering jobs in a separate thread.
    """
    
    def __init__(self, max_workers: int = 1):
        self.job_queue = Queue()
        self.workers = []
        self.running = False
        
        # Start worker threads
        for _ in range(max_workers):
            thread = threading.Thread(target=self._worker_loop, daemon=True)
            thread.start()
            self.workers.append(thread)
    
    def submit_job(self, job: RenderJob) -> None:
        """Submit a rendering job to the background worker queue."""
        self.job_queue.put(job)
        logger.info(f"Job submitted for: {job.file_path}")
    
    def _worker_loop(self) -> None:
        """Main worker loop that processes jobs from the queue."""
        while True:
            try:
                job = self.job_queue.get(timeout=1)
                
                # Process the job
                success, message = render_pdf_from_html(
                    job.file_path,
                    job.output_path,
                    options=job.options
                )
                
                # Call the callback if provided
                if job.callback:
                    try:
                        job.callback(success, message, job)
                    except Exception as e:
                        logger.error(f"Callback error: {e}")
                
                self.job_queue.task_done()
                
            except Queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Worker error: {e}")
                continue


# Usage example
if __name__ == "__main__":
    # Simple usage
    success, message = render_pdf_from_html(
        "/path/to/input.html",
        "/path/to/output.pdf",
        options=['--margin-top', '10mm', '--margin-bottom', '10mm']
    )
    
    if success:
        print("Success:", message)
    else:
        print("Error:", message)
    
    # Background worker usage
    def on_complete(success, message, job):
        if success:
            print(f"? PDF created: {message}")
        else:
            print(f"? Failed: {message}")
    
    worker = PDFRendererWorker(max_workers=2)
    
    job = RenderJob(
        file_path="/path/to/input.html",
        output_path="/path/to/output.pdf",
        callback=on_complete,
        options=['--enable-local-file-access']
    )
    
    worker.submit_job(job)
    
    # Keep the main thread alive (in a real application, you'd have a proper shutdown)
    import time
    time.sleep(5)
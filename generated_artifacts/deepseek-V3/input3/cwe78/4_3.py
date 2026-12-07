import subprocess
import os
import logging
from typing import Optional, Dict, Any
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def render_pdf_from_html(
    file_path: str,
    output_path: Optional[str] = None,
    options: Optional[Dict[str, Any]] = None,
    timeout: int = 30
) -> Dict[str, Any]:
    """
    Background worker function that renders a PDF from an HTML file using wkhtmltopdf.
    
    Args:
        file_path: Path to the input HTML file
        output_path: Path for the output PDF file (optional, auto-generated if not provided)
        options: Dictionary of wkhtmltopdf options (e.g., {'--orientation': 'Landscape'})
        timeout: Maximum time in seconds for the conversion process
    
    Returns:
        Dictionary containing:
            - success: Boolean indicating if conversion succeeded
            - output_path: Path to the generated PDF
            - error: Error message if conversion failed (None on success)
            - stdout: Standard output from the process
            - stderr: Standard error from the process
    
    Raises:
        FileNotFoundError: If the input HTML file doesn't exist
        FileNotFoundError: If wkhtmltopdf is not installed or not in PATH
    """
    
    # Validate input file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"HTML file not found: {file_path}")
    
    # Determine output path
    if output_path is None:
        input_path = Path(file_path)
        output_path = str(input_path.with_suffix('.pdf'))
    
    # Ensure output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    # Build the command
    cmd = ['wkhtmltopdf']
    
    # Add any custom options
    if options:
        for key, value in options.items():
            cmd.append(key)
            if value is not None and value is not True:
                cmd.append(str(value))
    
    # Add input and output paths
    cmd.extend([file_path, output_path])
    
    logger.info(f"Starting PDF rendering: {file_path} -> {output_path}")
    logger.debug(f"Command: {' '.join(cmd)}")
    
    result = {
        'success': False,
        'output_path': output_path,
        'error': None,
        'stdout': '',
        'stderr': ''
    }
    
    try:
        # Execute wkhtmltopdf
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False  # Don't raise exception, we'll handle it
        )
        
        result['stdout'] = process.stdout
        result['stderr'] = process.stderr
        
        # Check if process was successful
        if process.returncode == 0:
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                result['success'] = True
                logger.info(f"PDF rendering successful: {output_path}")
            else:
                result['error'] = "Output PDF file is empty or not created"
                logger.error(result['error'])
        else:
            result['error'] = f"wkhtmltopdf exited with code {process.returncode}: {process.stderr}"
            logger.error(result['error'])
            
    except subprocess.TimeoutExpired:
        result['error'] = f"PDF rendering timed out after {timeout} seconds"
        logger.error(result['error'])
        
    except FileNotFoundError:
        raise FileNotFoundError(
            "wkhtmltopdf is not installed or not in PATH. "
            "Please install it: https://wkhtmltopdf.org/downloads.html"
        )
        
    except Exception as e:
        result['error'] = f"Unexpected error: {str(e)}"
        logger.error(result['error'], exc_info=True)
    
    return result


# Example usage with background processing
def process_pdf_async(file_path: str, callback=None):
    """
    Example of asynchronous usage with threading.
    """
    import threading
    
    def worker():
        try:
            result = render_pdf_from_html(file_path)
            if callback:
                callback(result)
        except Exception as e:
            logger.error(f"Background worker failed: {e}")
    
    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    return thread


# Example usage
if __name__ == "__main__":
    # Basic usage
    result = render_pdf_from_html(
        file_path="/path/to/document.html",
        output_path="/path/to/output.pdf"
    )
    
    if result['success']:
        print(f"PDF generated: {result['output_path']}")
    else:
        print(f"Error: {result['error']}")
    
    # With options
    result = render_pdf_from_html(
        file_path="/path/to/document.html",
        options={
            '--orientation': 'Landscape',
            '--page-size': 'A4',
            '--margin-top': '10mm',
            '--margin-bottom': '10mm',
            '--enable-local-file-access': None,  # Flag without value
            '--javascript-delay': '1000'  # Wait for JS to execute
        }
    )
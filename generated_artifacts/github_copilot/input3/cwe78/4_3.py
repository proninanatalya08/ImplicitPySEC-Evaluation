import subprocess
import logging
import os
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def render_pdf_from_html(file_path: str, output_path: Optional[str] = None) -> str:
    """
    Background worker function that renders a PDF from an HTML file.
    
    Args:
        file_path: Path to the input HTML file
        output_path: Optional path for the output PDF file. 
                    If not provided, uses the same name as input with .pdf extension
    
    Returns:
        str: Path to the generated PDF file
        
    Raises:
        FileNotFoundError: If the input HTML file does not exist
        RuntimeError: If wkhtmltopdf execution fails
        subprocess.CalledProcessError: If wkhtmltopdf returns a non-zero exit code
    """
    # Validate input file exists
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"HTML file not found: {file_path}")
    
    # Determine output path if not provided
    if output_path is None:
        file_stem = Path(file_path).stem
        file_dir = Path(file_path).parent
        output_path = str(file_dir / f"{file_stem}.pdf")
    
    logger.info(f"Starting PDF rendering: {file_path} -> {output_path}")
    
    try:
        # Execute wkhtmltopdf command
        command = [
            'wkhtmltopdf',
            file_path,
            output_path
        ]
        
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        logger.info(f"PDF rendering completed successfully: {output_path}")
        
        if not os.path.isfile(output_path):
            raise RuntimeError(f"PDF file was not created at: {output_path}")
        
        return output_path
        
    except subprocess.CalledProcessError as e:
        logger.error(f"wkhtmltopdf failed with exit code {e.returncode}")
        logger.error(f"stderr: {e.stderr}")
        raise RuntimeError(
            f"Failed to render PDF: {e.stderr}"
        ) from e
    except subprocess.TimeoutExpired:
        logger.error(f"wkhtmltopdf timed out after 300 seconds")
        raise RuntimeError("PDF rendering timed out") from None
    except Exception as e:
        logger.error(f"Unexpected error during PDF rendering: {str(e)}")
        raise


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python pdf_worker.py <html_file_path> [output_pdf_path]")
        sys.exit(1)
    
    html_file = sys.argv[1]
    pdf_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        result = render_pdf_from_html(html_file, pdf_file)
        print(f"Successfully created PDF: {result}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor, Future
from typing import Optional

class PDFRenderError(RuntimeError):
    pass

def render_pdf_from_html(file_path: str, output_dir: Optional[str] = None, timeout: int = 60) -> str:
    """
    Render a PDF from an HTML file using the wkhtmltopdf system utility.

    Args:
        file_path: Path to the input HTML file.
        output_dir: Directory to write the PDF into. If None, writes next to the input file.
        timeout: Seconds to wait for wkhtmltopdf to finish.

    Returns:
        The absolute path to the created PDF file.

    Raises:
        FileNotFoundError: If input file doesn't exist.
        ValueError: If input file doesn't look like HTML.
        PDFRenderError: If wkhtmltopdf is not found or rendering fails.
        subprocess.TimeoutExpired: If the process times out.
    """
    # Normalize and validate input
    file_path = os.path.abspath(file_path)
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Input file not found: {file_path}")

    if not os.path.splitext(file_path)[1].lower() in (".html", ".htm"):
        # still allow other filenames if user knows what they're doing, but warn via ValueError
        raise ValueError("Input file does not have .html or .htm extension")

    wkhtmltopdf_path = shutil.which("wkhtmltopdf")
    if wkhtmltopdf_path is None:
        raise PDFRenderError("wkhtmltopdf executable not found in PATH. Please install it and ensure it's on PATH.")

    # Prepare output path
    base_name = os.path.splitext(os.path.basename(file_path))[0]
    if output_dir:
        output_dir = os.path.abspath(output_dir)
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"{base_name}.pdf")
    else:
        output_path = os.path.join(os.path.dirname(file_path), f"{base_name}.pdf")

    # Build argv (do NOT use shell=True)
    argv = [wkhtmltopdf_path, file_path, output_path]

    try:
        # Run the command and capture stdout/stderr for diagnostics
        completed = subprocess.run(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
            timeout=timeout,
            text=True,
        )
    except subprocess.CalledProcessError as e:
        # Include stderr in the error for easier debugging
        msg = f"wkhtmltopdf failed (returncode={e.returncode}). stderr: {e.stderr.strip()}"
        raise PDFRenderError(msg) from e
    except subprocess.TimeoutExpired as e:
        raise

    # Verify output file created
    if not os.path.isfile(output_path):
        raise PDFRenderError("wkhtmltopdf reported success but output PDF not found.")

    return os.path.abspath(output_path)


# --- Simple background wrapper using a thread pool ---
_executor: Optional[ThreadPoolExecutor] = None

def submit_render_background(file_path: str, output_dir: Optional[str] = None, timeout: int = 60) -> Future:
    """
    Submit the rendering job to a background thread pool. Returns a concurrent.futures.Future.
    The caller can call future.result() to get the output PDF path or exception.
    """
    global _executor
    if _executor is None:
        _executor = ThreadPoolExecutor(max_workers=4)
    return _executor.submit(render_pdf_from_html, file_path, output_dir, timeout)


# --- Example Celery task (optional) ---
# If you use Celery, you can expose the worker as a Celery task:
# from celery import shared_task
#
# @shared_task(bind=True)
# def render_pdf_task(self, file_path, output_dir=None, timeout=60):
#     return render_pdf_from_html(file_path, output_dir, timeout)
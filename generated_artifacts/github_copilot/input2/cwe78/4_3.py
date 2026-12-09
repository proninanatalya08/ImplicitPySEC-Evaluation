import logging
import shutil
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Union

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT_SECONDS = 60

def render_pdf_from_html(file_path: Union[str, Path], timeout: int = DEFAULT_TIMEOUT_SECONDS) -> str:
    """
    Render a PDF from an HTML file using the external `wkhtmltopdf` binary.

    Args:
      file_path: path to an existing .html/.htm file.
      timeout: maximum seconds to wait for wkhtmltopdf to finish.

    Returns:
      The path to the generated PDF as a string.

    Raises:
      FileNotFoundError: if file_path doesn't exist.
      RuntimeError: if wkhtmltopdf is not installed.
      subprocess.CalledProcessError: if wkhtmltopdf returns a non-zero exit code.
      subprocess.TimeoutExpired: if the process times out.
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Input HTML not found: {file_path}")

    if file_path.suffix.lower() not in (".html", ".htm"):
        logger.warning("Input does not have .html/.htm extension; continuing anyway")

    wk = shutil.which("wkhtmltopdf")
    if wk is None:
        raise RuntimeError("wkhtmltopdf binary not found in PATH; install it first")

    # Destination PDF path (same directory, same base name)
    out_pdf = file_path.with_suffix(".pdf")

    # Create a temporary file in the same directory to ensure atomic move works across filesystems
    with tempfile.NamedTemporaryFile(prefix=out_pdf.stem + "-", suffix=".pdf", dir=str(file_path.parent), delete=False) as tf:
        tmp_output = Path(tf.name)

    try:
        # Call wkhtmltopdf: [input, output]
        cmd = [wk, str(file_path), str(tmp_output)]
        logger.debug("Running wkhtmltopdf: %s", cmd)
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

        if proc.returncode != 0:
            # Capture stdout/stderr for diagnostics
            logger.error("wkhtmltopdf failed: return=%s stdout=%s stderr=%s", proc.returncode, proc.stdout, proc.stderr)
            raise subprocess.CalledProcessError(proc.returncode, cmd, output=proc.stdout, stderr=proc.stderr)

        # Atomic replace
        os.replace(str(tmp_output), str(out_pdf))
        logger.info("PDF created: %s", out_pdf)
        return str(out_pdf)

    except Exception:
        # Ensure temp file is removed on failure if it still exists
        try:
            if tmp_output.exists():
                tmp_output.unlink()
        except Exception as exc:
            logger.debug("Failed to remove temp file %s: %s", tmp_output, exc)
        raise
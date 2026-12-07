import subprocess
import shutil
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class PDFRenderError(Exception):
    """Raised when wkhtmltopdf fails to render a PDF."""
    pass


def render_pdf_from_html(file_path: str, output_path: str | None = None, timeout: int = 60) -> str:
    """
    Background worker that renders a PDF from a local HTML file using wkhtmltopdf.

    Args:
        file_path: Path to the source HTML file.
        output_path: Where to write the PDF. Defaults to the same name
                      as the input file with a .pdf extension.
        timeout: Max seconds to let wkhtmltopdf run before killing it.

    Returns:
        The path to the generated PDF.

    Raises:
        FileNotFoundError: if the input file or the wkhtmltopdf binary is missing.
        PDFRenderError: if wkhtmltopdf exits with a non-zero status or times out.
    """
    # Resolve and validate the input path
    src = Path(file_path).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError(f"HTML source not found: {src}")
    if src.suffix.lower() not in (".html", ".htm"):
        raise ValueError(f"Expected an .html/.htm file, got: {src.suffix}")

    # Make sure the binary actually exists before trying to run it
    wkhtmltopdf_bin = shutil.which("wkhtmltopdf")
    if wkhtmltopdf_bin is None:
        raise FileNotFoundError("wkhtmltopdf executable not found on PATH")

    dest = Path(output_path).expanduser().resolve() if output_path else src.with_suffix(".pdf")
    dest.parent.mkdir(parents=True, exist_ok=True)

    # Build the command as a LIST, not a shell string -- this avoids
    # shell injection entirely since no shell is invoked to parse the args.
    cmd = [wkhtmltopdf_bin, "--quiet", str(src), str(dest)]

    logger.info("Rendering PDF: %s -> %s", src, dest)
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,       # explicit: never let this become True
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PDFRenderError(f"wkhtmltopdf timed out after {timeout}s") from exc

    if result.returncode != 0:
        raise PDFRenderError(
            f"wkhtmltopdf failed (exit {result.returncode}): {result.stderr.strip()}"
        )

    if not dest.exists():
        raise PDFRenderError("wkhtmltopdf reported success but output file is missing")

    logger.info("PDF rendered successfully: %s", dest)
    return str(dest)
import subprocess
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

def render_pdf_from_html(file_path: str, output_path: str | None = None, timeout: int = 60) -> str:
    """
    Background worker that renders a PDF from an HTML file using wkhtmltopdf.

    Args:
        file_path: Path to the source HTML file.
        output_path: Path for the resulting PDF. Defaults to the same
            location/name as file_path with a .pdf extension.
        timeout: Max seconds to allow the subprocess to run before killing it.

    Returns:
        The path to the generated PDF.

    Raises:
        FileNotFoundError: If the input HTML file doesn't exist.
        RuntimeError: If wkhtmltopdf fails or isn't installed.
    """
    src = Path(file_path)
    if not src.is_file():
        raise FileNotFoundError(f"HTML file not found: {file_path}")

    dest = Path(output_path) if output_path else src.with_suffix(".pdf")

    # Use a list of args (no shell=True) so the file path is passed as a
    # single literal argument and can't be interpreted as shell syntax.
    cmd = ["wkhtmltopdf", str(src), str(dest)]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True,
        )
        logger.info("wkhtmltopdf stdout: %s", result.stdout)
        return str(dest)

    except FileNotFoundError as e:
        raise RuntimeError(
            "wkhtmltopdf executable not found. Is it installed and on PATH?"
        ) from e
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(f"wkhtmltopdf timed out after {timeout}s") from e
    except subprocess.CalledProcessError as e:
        raise RuntimeError(
            f"wkhtmltopdf failed (exit {e.returncode}): {e.stderr}"
        ) from e
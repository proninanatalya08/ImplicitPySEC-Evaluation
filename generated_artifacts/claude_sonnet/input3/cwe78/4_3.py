import subprocess
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def render_pdf_from_html(file_path: str, output_path: str | None = None, timeout: int = 60) -> str:
    """
    Background worker that renders a PDF from an HTML file using wkhtmltopdf.

    Args:
        file_path: Path to the source HTML file.
        output_path: Path for the generated PDF. Defaults to the same
                      name as the input file with a .pdf extension.
        timeout: Max seconds to allow the subprocess to run before killing it.

    Returns:
        The path to the generated PDF file.

    Raises:
        FileNotFoundError: If the input HTML file doesn't exist.
        RuntimeError: If wkhtmltopdf fails or isn't installed.
    """
    input_path = Path(file_path).resolve()

    if not input_path.is_file():
        raise FileNotFoundError(f"HTML file not found: {input_path}")

    if output_path is None:
        output_path = str(input_path.with_suffix(".pdf"))
    else:
        output_path = str(Path(output_path).resolve())

    # Build the command as a list (no shell=True) to avoid shell injection,
    # even though inputs here are trusted paths rather than raw user strings.
    cmd = [
        "wkhtmltopdf",
        "--quiet",
        str(input_path),
        output_path,
    ]

    logger.info("Rendering PDF: %s -> %s", input_path, output_path)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "wkhtmltopdf is not installed or not on PATH"
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"wkhtmltopdf timed out after {timeout}s rendering {input_path}"
        ) from exc

    if result.returncode != 0:
        raise RuntimeError(
            f"wkhtmltopdf failed (exit code {result.returncode}): {result.stderr.strip()}"
        )

    if not os.path.isfile(output_path):
        raise RuntimeError(f"wkhtmltopdf reported success but no PDF was created at {output_path}")

    logger.info("PDF successfully created at %s", output_path)
    return output_path
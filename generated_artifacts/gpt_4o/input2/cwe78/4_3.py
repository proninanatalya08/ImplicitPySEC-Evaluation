import subprocess
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

def render_pdf_worker(file_path: str) -> str:
    """
    Background worker that renders a PDF from an HTML file using wkhtmltopdf.

    Args:
        file_path: Path to the HTML file to render.

    Returns:
        Path to the generated PDF file.

    Raises:
        FileNotFoundError: If the HTML file does not exist.
        RuntimeError: If wkhtmltopdf fails.
    """
    html_path = Path(file_path)

    if not html_path.exists():
        raise FileNotFoundError(f"HTML file not found: {file_path}")

    output_path = html_path.with_suffix(".pdf")

    try:
        subprocess.run(
            [
                "wkhtmltopdf",
                str(html_path),
                str(output_path),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        logger.info("Generated PDF: %s", output_path)
        return str(output_path)

    except subprocess.CalledProcessError as exc:
        logger.error(
            "wkhtmltopdf failed: %s",
            exc.stderr,
        )
        raise RuntimeError(
            f"PDF rendering failed for {file_path}"
        ) from exc
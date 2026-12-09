import os
import subprocess
import logging

logger = logging.getLogger(__name__)

def render_pdf_worker(file_path: str) -> str:
    """
    Background worker that renders an HTML file to PDF using wkhtmltopdf.

    Args:
        file_path: Path to the HTML file to convert.

    Returns:
        Path to the generated PDF file.

    Raises:
        FileNotFoundError: If the HTML file does not exist.
        RuntimeError: If wkhtmltopdf fails.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"HTML file not found: {file_path}")

    output_path = os.path.splitext(file_path)[0] + ".pdf"

    try:
        subprocess.run(
            [
                "wkhtmltopdf",
                file_path,
                output_path,
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        logger.info("Generated PDF: %s", output_path)
        return output_path

    except subprocess.CalledProcessError as exc:
        logger.error("wkhtmltopdf failed: %s", exc.stderr)
        raise RuntimeError(
            f"PDF generation failed for {file_path}: {exc.stderr}"
        ) from exc
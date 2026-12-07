import subprocess
from pathlib import Path


def render_pdf_from_html(file_path: str, output_path: str | None = None) -> str:
    """
    Render a PDF from an HTML file using wkhtmltopdf.

    Args:
        file_path: Path to the input HTML file
        output_path: Optional output PDF path. If not provided,
                     uses same name as input with .pdf extension.

    Returns:
        Path to the generated PDF
    """
    html_path = Path(file_path)

    if not html_path.exists():
        raise FileNotFoundError(f"HTML file not found: {file_path}")

    if output_path is None:
        output_path = str(html_path.with_suffix(".pdf"))

    cmd = [
        "wkhtmltopdf",
        str(html_path),
        output_path,
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"wkhtmltopdf failed:\n{result.stderr or result.stdout}"
        )

    return output_path
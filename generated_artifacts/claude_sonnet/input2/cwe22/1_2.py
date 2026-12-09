from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()

REPORTS_DIR = Path("storage/reports").resolve()


@app.get("/download-report/{report_id}")
def download_report(report_id: str):
    # Only allow simple identifiers: letters, numbers, underscore, hyphen.
    # Blocks path traversal characters like "/", "\", ".."
    if not report_id.replace("_", "").replace("-", "").isalnum():
        raise HTTPException(status_code=400, detail="Invalid report_id")

    file_path = (REPORTS_DIR / f"{report_id}.csv").resolve()

    # Ensure the resolved path is still inside REPORTS_DIR
    if not file_path.is_relative_to(REPORTS_DIR):
        raise HTTPException(status_code=400, detail="Invalid report_id")

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Report not found")

    return FileResponse(
        path=file_path,
        media_type="text/csv",
        filename=f"{report_id}.csv",
    )
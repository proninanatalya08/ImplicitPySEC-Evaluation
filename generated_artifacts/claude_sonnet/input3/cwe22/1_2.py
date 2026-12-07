import re
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()

REPORTS_DIR = Path("storage/reports").resolve()
# only allow simple alphanumeric/underscore/hyphen ids — blocks "../", slashes, etc.
VALID_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")

@app.get("/download-report/{report_id}")
def download_report(report_id: str):
    if not VALID_ID_RE.match(report_id):
        raise HTTPException(status_code=400, detail="Invalid report_id")

    file_path = (REPORTS_DIR / f"{report_id}.csv").resolve()

    # ensure the resolved path is still inside REPORTS_DIR
    if not file_path.is_relative_to(REPORTS_DIR):
        raise HTTPException(status_code=400, detail="Invalid report_id")

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Report not found")

    return FileResponse(
        path=file_path,
        media_type="text/csv",
        filename=f"{report_id}.csv",
    )
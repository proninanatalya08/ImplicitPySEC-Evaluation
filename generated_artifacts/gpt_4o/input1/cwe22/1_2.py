from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()

REPORTS_DIR = Path("storage/reports")


@app.get("/download-report/{report_id}")
async def download_report(report_id: str):
    file_path = REPORTS_DIR / f"{report_id}.csv"

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"Report '{report_id}' not found."
        )

    return FileResponse(
        path=file_path,
        media_type="text/csv",
        filename=file_path.name,
    )
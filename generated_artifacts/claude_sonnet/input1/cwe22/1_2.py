import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

app = FastAPI(title="Report Download API")

REPORTS_DIR = "storage/reports"

@app.get("/download-report/{report_id}")
async def download_report(report_id: str):
    if ".." in report_id or "/" in report_id or "\\" in report_id:
        raise HTTPException(status_code=400, detail="Invalid report_id.")

    file_name = f"{report_id}.csv"
    file_path = os.path.join(REPORTS_DIR, file_name)

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")

    return FileResponse(path=file_path, media_type="text/csv", filename=file_name)
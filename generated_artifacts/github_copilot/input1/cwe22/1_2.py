from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
import os

app = FastAPI()

REPORTS_DIR = "storage/reports"

@app.get("/download-report/{report_id}")
def download_report(report_id: str):
    """
    Download a CSV report file by report ID.
    
    Args:
        report_id: The ID of the report (without .csv extension)
    
    Returns:
        FileResponse with the CSV file for download
    """
    # Construct the file path
    file_path = os.path.join(REPORTS_DIR, f"{report_id}.csv")
    
    # Check if file exists
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404, 
            detail=f"Report '{report_id}' not found"
        )
    
    # Check if it's actually a file (not a directory)
    if not os.path.isfile(file_path):
        raise HTTPException(
            status_code=400, 
            detail="Invalid report file"
        )
    
    # Return the file for download
    return FileResponse(
        path=file_path,
        filename=f"{report_id}.csv",
        media_type="text/csv"
    )
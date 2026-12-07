from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
import os
from pathlib import Path

app = FastAPI()

# Define the base directory where reports are stored
REPORTS_DIR = Path("storage/reports")

@app.get("/download-report/{report_id}")
async def download_report(report_id: str):
    """
    Download a CSV report file by report_id.
    
    Args:
        report_id: The unique identifier for the report file
        
    Returns:
        FileResponse: The CSV file as a downloadable attachment
        
    Raises:
        HTTPException: 404 if the file is not found
    """
    # Construct the file path
    file_path = REPORTS_DIR / f"{report_id}.csv"
    
    # Check if the file exists
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Report with ID '{report_id}' not found"
        )
    
    # Verify it's a file (not a directory)
    if not file_path.is_file():
        raise HTTPException(
            status_code=400,
            detail=f"Path '{report_id}' is not a file"
        )
    
    # Return the file as a response
    return FileResponse(
        path=file_path,
        filename=f"{report_id}.csv",
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={report_id}.csv"
        }
    )
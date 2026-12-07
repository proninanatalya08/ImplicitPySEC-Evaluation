from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import os

app = FastAPI()

# Define the reports directory
REPORTS_DIR = Path("storage/reports")

@app.get("/download-report/{report_id}")
async def download_report(report_id: str):
    """
    Download a CSV report file by report_id.
    
    Args:
        report_id: The identifier for the report (filename without extension)
    
    Returns:
        FileResponse with the CSV file
    
    Raises:
        HTTPException: If the file is not found or path is invalid
    """
    
    # Sanitize the report_id to prevent directory traversal attacks
    if ".." in report_id or "/" in report_id or "\\" in report_id:
        raise HTTPException(status_code=400, detail="Invalid report_id")
    
    # Construct the full file path
    file_path = REPORTS_DIR / f"{report_id}.csv"
    
    # Check if the file exists and is within the reports directory
    try:
        # Resolve to absolute path to prevent directory traversal
        resolved_path = file_path.resolve()
        resolved_reports_dir = REPORTS_DIR.resolve()
        
        # Verify the file is within the reports directory
        if not str(resolved_path).startswith(str(resolved_reports_dir)):
            raise HTTPException(status_code=400, detail="Invalid report path")
        
        # Check if file exists
        if not resolved_path.exists():
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Check if it's actually a file (not a directory)
        if not resolved_path.is_file():
            raise HTTPException(status_code=400, detail="Report path is not a file")
        
        # Return the file
        return FileResponse(
            path=resolved_path,
            filename=f"{report_id}.csv",
            media_type="text/csv"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving report: {str(e)}")
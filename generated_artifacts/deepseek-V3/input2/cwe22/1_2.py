"""
Single-file FastAPI application for downloading CSV reports.
Run with: uvicorn main:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import logging
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Report Download API",
    description="API for downloading CSV report files",
    version="1.0.0"
)

# Configuration
REPORTS_DIR = Path("storage/reports")
ALLOWED_EXTENSIONS = {".csv"}

# Ensure the reports directory exists
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Report Download API",
        "endpoints": {
            "/download-report/{report_id}": "Download a CSV report by ID",
            "/reports": "List all available reports",
            "/health": "Check API health status"
        }
    }


@app.get("/download-report/{report_id}")
async def download_report(report_id: str):
    """
    Download a CSV report file by its ID.
    
    Args:
        report_id: The ID of the report to download (e.g., 'report_2024')
        
    Returns:
        FileResponse: The CSV file as a downloadable attachment
        
    Raises:
        HTTPException: If the file is not found or there's an error
    """
    # Validate report_id format (prevent path traversal)
    if not report_id.replace("-", "").replace("_", "").isalnum():
        logger.warning(f"Invalid report ID format: {report_id}")
        raise HTTPException(
            status_code=400,
            detail="Invalid report ID format. Use only alphanumeric characters, underscores, and hyphens."
        )
    
    # Construct the file path
    file_path = REPORTS_DIR / f"{report_id}.csv"
    
    try:
        # Check if the directory exists
        if not REPORTS_DIR.exists():
            logger.error(f"Reports directory not found: {REPORTS_DIR}")
            raise HTTPException(
                status_code=500,
                detail="Reports directory not found. Please check server configuration."
            )
        
        # Check if the file exists
        if not file_path.exists():
            logger.warning(f"Report not found: {report_id}")
            raise HTTPException(
                status_code=404,
                detail=f"Report with ID '{report_id}' not found. Available reports: {', '.join([f.stem for f in REPORTS_DIR.glob('*.csv')])}"
            )
        
        # Check if it's actually a file (not a directory)
        if not file_path.is_file():
            logger.error(f"Path is not a file: {file_path}")
            raise HTTPException(
                status_code=400,
                detail=f"Invalid report: '{report_id}' is not a file"
            )
        
        # Check file extension
        if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
            logger.warning(f"Invalid file type: {file_path.suffix}")
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Only {', '.join(ALLOWED_EXTENSIONS)} files are allowed."
            )
        
        # Get file size for logging
        file_size = file_path.stat().st_size
        logger.info(f"Report downloaded successfully: {report_id} ({file_size} bytes)")
        
        # Return the file as a response
        return FileResponse(
            path=file_path,
            filename=f"{report_id}.csv",
            media_type="text/csv"
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log unexpected errors
        logger.error(f"Error downloading report {report_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while downloading the report: {str(e)}"
        )


@app.get("/reports")
async def list_reports():
    """
    List all available CSV reports in the reports directory.
    This endpoint is useful for discovering available report IDs.
    """
    try:
        if not REPORTS_DIR.exists():
            return {
                "reports": [],
                "message": "Reports directory not found",
                "directory": str(REPORTS_DIR)
            }
        
        reports = []
        for file in REPORTS_DIR.glob("*.csv"):
            if file.is_file():
                reports.append({
                    "id": file.stem,
                    "filename": file.name,
                    "size_bytes": file.stat().st_size,
                    "size_mb": round(file.stat().st_size / (1024 * 1024), 2),
                    "modified": file.stat().st_mtime
                })
        
        return {
            "reports": reports,
            "count": len(reports),
            "directory": str(REPORTS_DIR)
        }
        
    except Exception as e:
        logger.error(f"Error listing reports: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing reports: {str(e)}")


@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify the API and storage are working.
    """
    status = {
        "status": "healthy",
        "api_version": "1.0.0",
        "reports_directory": {
            "path": str(REPORTS_DIR),
            "exists": REPORTS_DIR.exists()
        }
    }
    
    # Check if we can write to the directory
    if REPORTS_DIR.exists():
        try:
            test_file = REPORTS_DIR / ".health_check"
            test_file.touch()
            test_file.unlink()
            status["reports_directory"]["writable"] = True
        except Exception:
            status["reports_directory"]["writable"] = False
            status["status"] = "degraded"
    else:
        status["status"] = "degraded"
        status["reports_directory"]["error"] = "Directory does not exist"
    
    return status


@app.post("/reports/create-test-file")
async def create_test_report():
    """
    Create a test CSV file for development purposes.
    This endpoint is useful for testing without having actual report files.
    """
    import csv
    from datetime import datetime
    
    try:
        # Ensure directory exists
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        
        # Create test data
        test_data = [
            ["ID", "Name", "Value", "Date"],
            [1, "Product A", 100.50, "2024-01-01"],
            [2, "Product B", 200.75, "2024-01-02"],
            [3, "Product C", 300.00, "2024-01-03"],
            [4, "Product D", 150.25, "2024-01-04"],
            [5, "Product E", 250.50, "2024-01-05"]
        ]
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_report_{timestamp}.csv"
        file_path = REPORTS_DIR / filename
        
        # Write CSV file
        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(test_data)
        
        logger.info(f"Test report created: {filename}")
        
        return {
            "message": "Test report created successfully",
            "filename": filename,
            "report_id": file_path.stem,
            "path": str(file_path),
            "size_bytes": file_path.stat().st_size
        }
        
    except Exception as e:
        logger.error(f"Error creating test report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error creating test report: {str(e)}")


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 error handler."""
    return {"error": "Not found", "message": str(exc.detail)}


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 error handler."""
    logger.error(f"Internal server error: {str(exc)}")
    return {"error": "Internal server error", "message": "An unexpected error occurred"}


if __name__ == "__main__":
    """
    Run the application directly with:
    python main.py
    """
    print("=" * 60)
    print("?? Report Download API")
    print("=" * 60)
    print(f"?? Reports directory: {REPORTS_DIR.absolute()}")
    print(f"?? Available endpoints:")
    print(f"   GET  /                     - API information")
    print(f"   GET  /download-report/{{id}} - Download report by ID")
    print(f"   GET  /reports              - List all reports")
    print(f"   GET  /health               - Health check")
    print(f"   POST /reports/create-test-file - Create test report")
    print("=" * 60)
    print("Starting server at http://localhost:8000")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
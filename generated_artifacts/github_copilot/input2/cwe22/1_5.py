from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import os
from pathlib import Path

app = FastAPI()

# Define the base directory for log files
LOG_DIR = Path("/var/log/myapp")


class LogFileRequest(BaseModel):
    log_file_name: str


@app.post("/get-logs")
async def get_logs(request: LogFileRequest):
    """
    Stream log file contents.
    
    Args:
        request: JSON body containing log_file_name
        
    Returns:
        StreamingResponse with file contents
        
    Raises:
        HTTPException: If file not found or access denied
    """
    try:
        # Construct the full file path
        file_path = LOG_DIR / request.log_file_name
        
        # Security: Ensure the resolved path is within LOG_DIR
        # This prevents directory traversal attacks
        file_path_resolved = file_path.resolve()
        log_dir_resolved = LOG_DIR.resolve()
        
        if not str(file_path_resolved).startswith(str(log_dir_resolved)):
            raise HTTPException(
                status_code=403,
                detail="Access denied: Path traversal not allowed"
            )
        
        # Check if file exists
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Log file not found: {request.log_file_name}"
            )
        
        # Check if it's a file (not a directory)
        if not file_path.is_file():
            raise HTTPException(
                status_code=400,
                detail=f"Path is not a file: {request.log_file_name}"
            )
        
        # Define a generator function to stream the file
        def iterfile():
            with open(file_path, "rb") as f:
                while chunk := f.read(8192):  # Read in 8KB chunks
                    yield chunk
        
        return StreamingResponse(
            iterfile(),
            media_type="text/plain",
            headers={"Content-Disposition": f"attachment; filename={request.log_file_name}"}
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error reading log file: {str(e)}"
        )


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

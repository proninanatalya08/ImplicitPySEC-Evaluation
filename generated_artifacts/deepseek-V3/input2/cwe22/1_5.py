from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import os
import aiofiles
import logging
from typing import Optional

app = FastAPI()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Base directory for log files
LOG_DIR = "/var/log/myapp/"

class LogRequest(BaseModel):
    log_file_name: str

async def file_streamer(file_path: str):
    """Async generator to stream file contents line by line."""
    try:
        async with aiofiles.open(file_path, 'r') as file:
            # Read the file in chunks for better performance
            while True:
                chunk = await file.read(1024 * 1024)  # Read 1MB chunks
                if not chunk:
                    break
                yield chunk
    except Exception as e:
        logger.error(f"Error streaming file: {e}")
        raise

async def file_streamer_lines(file_path: str):
    """Async generator to stream file contents line by line."""
    try:
        async with aiofiles.open(file_path, 'r') as file:
            async for line in file:
                yield line
    except Exception as e:
        logger.error(f"Error streaming file: {e}")
        raise

def validate_file_path(log_file_name: str) -> str:
    """
    Validate and construct the full file path.
    This prevents directory traversal attacks by validating the filename.
    """
    # Security: Ensure the filename doesn't contain path traversal
    if ".." in log_file_name or "/" in log_file_name or "\\" in log_file_name:
        raise HTTPException(
            status_code=400,
            detail="Invalid file name. Path traversal not allowed."
        )
    
    file_path = os.path.join(LOG_DIR, log_file_name)
    
    # Security: Ensure the resolved path is within the LOG_DIR
    resolved_path = os.path.realpath(file_path)
    resolved_log_dir = os.path.realpath(LOG_DIR)
    
    if not resolved_path.startswith(resolved_log_dir):
        raise HTTPException(
            status_code=400,
            detail="Access denied. File must be within the log directory."
        )
    
    # Check if file exists
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail=f"File '{log_file_name}' not found in {LOG_DIR}"
        )
    
    # Check if it's a file (not a directory)
    if not os.path.isfile(file_path):
        raise HTTPException(
            status_code=400,
            detail=f"'{log_file_name}' is not a file"
        )
    
    return file_path

@app.post("/get-logs")
async def get_logs(request: LogRequest):
    """
    POST endpoint to stream log file contents.
    
    Request body:
    {
        "log_file_name": "app.log"
    }
    
    Returns: Streaming response with file contents
    """
    try:
        # Validate and construct file path
        file_path = validate_file_path(request.log_file_name)
        
        # Get file size for Content-Length header (optional)
        file_size = os.path.getsize(file_path)
        
        # Return streaming response
        return StreamingResponse(
            file_streamer(file_path),
            media_type="text/plain",
            headers={
                "Content-Disposition": f"attachment; filename={request.log_file_name}",
                "Content-Length": str(file_size),
                "X-File-Size": str(file_size)
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

# Optional: Add endpoint to list available log files
@app.get("/list-logs")
async def list_log_files():
    """List all log files in the directory (helper endpoint)."""
    try:
        if not os.path.exists(LOG_DIR):
            raise HTTPException(
                status_code=404,
                detail=f"Log directory '{LOG_DIR}' not found"
            )
        
        files = []
        for file in os.listdir(LOG_DIR):
            file_path = os.path.join(LOG_DIR, file)
            if os.path.isfile(file_path):
                files.append({
                    "name": file,
                    "size": os.path.getsize(file_path),
                    "modified": os.path.getmtime(file_path)
                })
        
        return {"files": files}
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing files: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
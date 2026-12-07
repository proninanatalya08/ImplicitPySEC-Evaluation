from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import os
from pathlib import Path

app = FastAPI()

# Define request model
class LogRequest(BaseModel):
    log_file_name: str

# Base directory for logs
LOG_BASE_PATH = Path("/var/log/myapp/")

@app.post("/get-logs")
async def get_logs(request: LogRequest):
    """
    Stream log file contents from /var/log/myapp/
    
    Args:
        request: JSON body containing log_file_name key
        
    Returns:
        StreamingResponse with file contents
        
    Raises:
        HTTPException: If file not found or path traversal attempted
    """
    
    # Validate and construct safe file path
    file_name = request.log_file_name
    
    # Prevent directory traversal attacks
    if ".." in file_name or file_name.startswith("/"):
        raise HTTPException(status_code=400, detail="Invalid file name")
    
    # Construct full path
    file_path = LOG_BASE_PATH / file_name
    
    # Verify the file is within the allowed directory
    try:
        file_path = file_path.resolve()
        LOG_BASE_PATH.resolve()
        if not str(file_path).startswith(str(LOG_BASE_PATH.resolve())):
            raise HTTPException(status_code=400, detail="Invalid file path")
    except Exception as e:
        raise HTTPException(status_code=400, detail="Invalid file path")
    
    # Check if file exists
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Log file not found")
    
    # Check if it's a file (not directory)
    if not file_path.is_file():
        raise HTTPException(status_code=400, detail="Path is not a file")
    
    # Stream file function
    async def file_streamer():
        with open(file_path, "rb") as f:
            while True:
                chunk = f.read(1024 * 1024)  # Read 1MB chunks
                if not chunk:
                    break
                yield chunk
    
    return StreamingResponse(
        file_streamer(),
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename={file_name}"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
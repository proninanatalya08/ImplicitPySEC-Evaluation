from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
import os
from pathlib import Path

app = FastAPI()

# Define the log directory
LOG_DIR = Path("/var/log/myapp")

@app.post("/get-logs")
async def get_logs(request: Request):
    """
    POST endpoint to stream log file contents.
    
    Request body should contain:
    {
        "log_file_name": "filename.log"
    }
    """
    try:
        # Parse JSON body
        body = await request.json()
        log_file_name = body.get("log_file_name")
        
        # Validate log_file_name is provided
        if not log_file_name:
            raise HTTPException(
                status_code=400,
                detail="log_file_name is required"
            )
        
        # Security check: prevent directory traversal attacks
        if ".." in log_file_name or log_file_name.startswith("/"):
            raise HTTPException(
                status_code=400,
                detail="Invalid log_file_name: path traversal not allowed"
            )
        
        # Construct full file path
        file_path = LOG_DIR / log_file_name
        
        # Verify file exists and is within the log directory
        try:
            file_path = file_path.resolve()
            if not file_path.is_relative_to(LOG_DIR.resolve()):
                raise HTTPException(
                    status_code=400,
                    detail="log_file_name must be within /var/log/myapp"
                )
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="log_file_name must be within /var/log/myapp"
            )
        
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Log file not found: {log_file_name}"
            )
        
        if not file_path.is_file():
            raise HTTPException(
                status_code=400,
                detail=f"Path is not a file: {log_file_name}"
            )
        
        # Define streaming function
        async def stream_file():
            """Stream file contents in chunks"""
            chunk_size = 8192  # 8KB chunks
            with open(file_path, "rb") as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    yield chunk
        
        # Return streaming response
        return StreamingResponse(
            stream_file(),
            media_type="text/plain",
            headers={
                "Content-Disposition": f"attachment; filename={file_path.name}"
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

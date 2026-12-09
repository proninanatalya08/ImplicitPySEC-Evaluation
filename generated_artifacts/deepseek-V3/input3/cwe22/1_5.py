from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import os
import json
from pathlib import Path
import asyncio

app = FastAPI()

# Constants
LOG_DIR = Path("/var/log/myapp/")

class LogRequest(BaseModel):
    log_file_name: str

def validate_file_path(file_name: str) -> Path:
    """
    Validate that the requested file exists and is within the allowed directory.
    Prevents path traversal attacks.
    """
    # Clean the filename to prevent path traversal
    clean_name = os.path.basename(file_name)
    file_path = LOG_DIR / clean_name
    
    # Resolve to absolute path and verify it's inside LOG_DIR
    try:
        resolved_path = file_path.resolve()
        # Ensure the resolved path is within LOG_DIR
        if not str(resolved_path).startswith(str(LOG_DIR.resolve())):
            raise HTTPException(status_code=400, detail="Invalid file path")
        
        if not resolved_path.exists():
            raise HTTPException(status_code=404, detail="Log file not found")
        
        if not resolved_path.is_file():
            raise HTTPException(status_code=400, detail="Path is not a file")
        
        return resolved_path
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid file path: {str(e)}")

async def stream_file(file_path: Path):
    """
    Generator that streams file contents line by line.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            # Stream line by line
            for line in file:
                yield line
                # Small delay to avoid overwhelming the client
                await asyncio.sleep(0.001)
    except UnicodeDecodeError:
        # Try binary mode if UTF-8 fails
        try:
            with open(file_path, "rb") as file:
                while True:
                    chunk = file.read(1024 * 8)  # 8KB chunks
                    if not chunk:
                        break
                    yield chunk
                    await asyncio.sleep(0.001)
        except Exception as e:
            error_msg = json.dumps({"error": f"Error reading file: {str(e)}"})
            yield error_msg.encode()
    except Exception as e:
        error_msg = json.dumps({"error": f"Error reading file: {str(e)}"})
        yield error_msg.encode()

@app.post("/get-logs")
async def get_logs(request: LogRequest):
    """
    POST endpoint that streams the contents of a log file.
    
    Request body:
    {
        "log_file_name": "application.log"
    }
    
    Returns:
        StreamingResponse with the file contents
    """
    try:
        # Validate and get file path
        file_path = validate_file_path(request.log_file_name)
        
        # Return streaming response
        return StreamingResponse(
            stream_file(file_path),
            media_type="text/plain",
            headers={
                "Content-Disposition": f"attachment; filename={file_path.name}",
                "X-Log-File": file_path.name
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
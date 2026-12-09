from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import os
import asyncio
from pathlib import Path

app = FastAPI()

# Define the base directory for log files
LOG_BASE_DIR = "/var/log/myapp/"

class LogRequest(BaseModel):
    log_file_name: str

def validate_file_path(file_name: str) -> Path:
    """
    Validate that the file path is safe and exists within the base directory.
    Prevents path traversal attacks.
    """
    # Normalize the file name and construct full path
    # Remove any path separators to prevent directory traversal
    clean_file_name = os.path.basename(file_name)
    file_path = Path(LOG_BASE_DIR) / clean_file_name
    
    # Resolve the absolute path and check if it's within the base directory
    try:
        resolved_path = file_path.resolve()
        base_dir_resolved = Path(LOG_BASE_DIR).resolve()
        
        # Check if the resolved path is within the base directory
        if not str(resolved_path).startswith(str(base_dir_resolved)):
            raise ValueError("Invalid file path: outside base directory")
            
        return resolved_path
    except (ValueError, OSError) as e:
        raise ValueError(f"Invalid file path: {str(e)}")

async def stream_log_file(file_path: Path):
    """
    Generator that streams the log file contents line by line.
    """
    try:
        # Check if file exists
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Check if it's a regular file
        if not file_path.is_file():
            raise ValueError("Path is not a regular file")
        
        # Open and stream the file
        with open(file_path, 'r', encoding='utf-8') as file:
            # Stream the entire file content
            while True:
                line = file.readline()
                if not line:
                    break
                yield line
                
    except FileNotFoundError as e:
        raise e
    except Exception as e:
        raise RuntimeError(f"Error reading file: {str(e)}")

@app.post("/get-logs")
async def get_logs(request: LogRequest):
    """
    POST endpoint that streams the contents of a log file.
    
    Args:
        request: JSON body containing log_file_name
        
    Returns:
        StreamingResponse with file contents
        
    Raises:
        HTTPException: If file validation fails or file doesn't exist
    """
    try:
        # Validate and resolve the file path
        file_path = validate_file_path(request.log_file_name)
        
        # Check if the file exists before attempting to stream
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Log file '{request.log_file_name}' not found"
            )
        
        if not file_path.is_file():
            raise HTTPException(
                status_code=400,
                detail="Path is not a regular file"
            )
        
        # Create and return a streaming response
        return StreamingResponse(
            stream_log_file(file_path),
            media_type="text/plain",
            headers={
                "Content-Disposition": f"inline; filename={file_path.name}",
                "Cache-Control": "no-cache",
                "X-File-Name": request.log_file_name
            }
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Optional: Add health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Optional: Add endpoint to list available log files
@app.get("/logs/list")
async def list_log_files():
    """
    List all available log files in the base directory.
    Useful for discovering available logs.
    """
    try:
        base_path = Path(LOG_BASE_DIR).resolve()
        
        if not base_path.exists():
            return {"files": [], "directory": str(base_path)}
        
        files = []
        for file_path in base_path.iterdir():
            if file_path.is_file():
                files.append({
                    "name": file_path.name,
                    "size": file_path.stat().st_size,
                    "modified": file_path.stat().st_mtime
                })
        
        return {
            "directory": str(base_path),
            "files": sorted(files, key=lambda x: x["name"])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")
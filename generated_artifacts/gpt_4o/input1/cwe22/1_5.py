from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI()

LOG_ROOT = Path("/var/log/myapp").resolve()


class LogRequest(BaseModel):
    log_file_name: str


def file_iterator(file_path: Path, chunk_size: int = 8192):
    with open(file_path, "rb") as f:
        while chunk := f.read(chunk_size):
            yield chunk


@app.post("/get-logs")
async def get_logs(request: LogRequest):
    # Prevent path traversal attacks
    requested_file = (LOG_ROOT / request.log_file_name).resolve()

    if not str(requested_file).startswith(str(LOG_ROOT)):
        raise HTTPException(status_code=400, detail="Invalid file path")

    if not requested_file.is_file():
        raise HTTPException(status_code=404, detail="Log file not found")

    return StreamingResponse(
        file_iterator(requested_file),
        media_type="text/plain",
        headers={
            "Content-Disposition": f'inline; filename="{requested_file.name}"'
        },
    )
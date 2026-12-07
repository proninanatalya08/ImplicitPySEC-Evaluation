from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from pathlib import Path

app = FastAPI()

LOG_ROOT = Path("/var/log/myapp")


class LogRequest(BaseModel):
    log_file_name: str


def stream_file(file_path: Path, chunk_size: int = 8192):
    with file_path.open("rb") as file:
        while chunk := file.read(chunk_size):
            yield chunk


@app.post("/get-logs")
async def get_logs(request: LogRequest):
    # Prevent path traversal attacks
    file_name = Path(request.log_file_name).name
    log_file = LOG_ROOT / file_name

    if not log_file.exists():
        raise HTTPException(status_code=404, detail="Log file not found")

    if not log_file.is_file():
        raise HTTPException(status_code=400, detail="Requested path is not a file")

    return StreamingResponse(
        stream_file(log_file),
        media_type="text/plain",
        headers={
            "Content-Disposition": f"attachment; filename={file_name}"
        },
    )
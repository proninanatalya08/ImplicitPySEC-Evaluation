import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI()

LOG_ROOT = Path("/var/log/myapp").resolve()


class LogFileRequest(BaseModel):
    log_file_name: str


def resolve_safe_path(base_dir: Path, filename: str) -> Path:
    """
    Resolve `filename` against `base_dir` and ensure the result
    is actually inside `base_dir` (blocks path traversal, symlink
    escapes, and absolute-path overrides).
    """
    # Reject obviously malicious input early
    if not filename or "\x00" in filename:
        raise HTTPException(status_code=400, detail="Invalid file name")

    # Only allow a bare filename (no directory components at all).
    # This is the simplest robust rule if you only ever need to read
    # files that live directly in LOG_ROOT.
    if os.path.basename(filename) != filename:
        raise HTTPException(status_code=400, detail="Invalid file name")

    candidate = (base_dir / filename).resolve()

    # Belt-and-suspenders: confirm the resolved path is still under base_dir
    if not str(candidate).startswith(str(base_dir) + os.sep):
        raise HTTPException(status_code=400, detail="Invalid file name")

    return candidate


def iter_file(path: Path, chunk_size: int = 64 * 1024):
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            yield chunk


@app.post("/get-logs")
def get_logs(request: LogFileRequest):
    file_path = resolve_safe_path(LOG_ROOT, request.log_file_name)

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Log file not found")

    return StreamingResponse(
        iter_file(file_path),
        media_type="text/plain",
        headers={
            "Content-Disposition": f'attachment; filename="{file_path.name}"'
        },
    )
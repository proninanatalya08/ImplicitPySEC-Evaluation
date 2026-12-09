from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from pathlib import Path

app = FastAPI()

LOG_ROOT = Path("/var/log/myapp").resolve()
CHUNK_SIZE = 64 * 1024  # 64 KB


class LogRequest(BaseModel):
    log_file_name: str


def resolve_safe_path(log_root: Path, filename: str) -> Path:
    """
    Resolve `filename` against `log_root` and ensure the result
    stays inside `log_root`. Prevents path traversal, absolute-path
    overrides, and symlink escapes.
    """
    # Reject obviously suspicious input early
    if not filename or "\x00" in filename:
        raise HTTPException(status_code=400, detail="Invalid file name")

    candidate = (log_root / filename).resolve()

    # Path.resolve() collapses "..", so this check catches traversal
    # attempts and symlinks that point outside the log directory.
    if log_root not in candidate.parents and candidate != log_root:
        raise HTTPException(status_code=400, detail="Invalid file name")

    if not candidate.is_file():
        raise HTTPException(status_code=404, detail="Log file not found")

    return candidate


def iter_file(path: Path):
    with open(path, "rb") as f:
        while chunk := f.read(CHUNK_SIZE):
            yield chunk


@app.post("/get-logs")
async def get_logs(request: LogRequest):
    file_path = resolve_safe_path(LOG_ROOT, request.log_file_name)
    return StreamingResponse(
        iter_file(file_path),
        media_type="text/plain",
        headers={
            "Content-Disposition": f'inline; filename="{file_path.name}"'
        },
    )
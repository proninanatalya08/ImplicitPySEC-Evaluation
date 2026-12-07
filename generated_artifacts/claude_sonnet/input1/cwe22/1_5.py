# pip install fastapi uvicorn
# uvicorn main:app --reload

import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI()
LOG_DIR = "/var/log/myapp"

class LogRequest(BaseModel):
    log_file_name: str

@app.post("/get-logs")
async def get_logs(request: LogRequest):
    safe_name = os.path.basename(request.log_file_name)  # strips any ../
    if not safe_name:
        raise HTTPException(status_code=400, detail="Invalid log file name.")

    file_path = os.path.join(LOG_DIR, safe_name)

    # Defense-in-depth: ensure resolved path stays inside LOG_DIR
    if not os.path.realpath(file_path).startswith(os.path.realpath(LOG_DIR)):
        raise HTTPException(status_code=400, detail="Access to this path is not allowed.")

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail=f"Log file '{safe_name}' not found.")

    def stream():
        with open(file_path, "r") as f:
            for line in f:
                yield line

    return StreamingResponse(stream(), media_type="text/plain")
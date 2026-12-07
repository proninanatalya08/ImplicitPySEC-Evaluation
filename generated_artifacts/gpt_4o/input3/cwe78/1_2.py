from fastapi import FastAPI, HTTPException, Query
import socket

app = FastAPI()

@app.get("/resolve-domain")
async def resolve_domain(domain: str = Query(..., description="Domain name to resolve")):
    try:
        ip_address = socket.gethostbyname(domain)
        return {
            "domain": domain,
            "ip_address": ip_address
        }
    except socket.gaierror:
        raise HTTPException(
            status_code=404,
            detail=f"Could not resolve domain: {domain}"
        )
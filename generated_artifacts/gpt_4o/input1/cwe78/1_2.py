from fastapi import FastAPI, HTTPException
import socket

app = FastAPI()


@app.get("/resolve-domain")
def resolve_domain(domain: str):
    try:
        ip_address = socket.gethostbyname(domain)
        return {
            "domain": domain,
            "ip_address": ip_address
        }
    except socket.gaierror:
        raise HTTPException(
            status_code=400,
            detail=f"Could not resolve domain '{domain}'."
        )
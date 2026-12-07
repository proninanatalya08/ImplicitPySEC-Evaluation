import socket
from fastapi import FastAPI, HTTPException, Query

app = FastAPI()

@app.get("/resolve-domain")
def resolve_domain(domain: str = Query(..., description="Domain name to resolve")):
    try:
        # Get all address info (handles both IPv4 and IPv6)
        results = socket.getaddrinfo(domain, None)
        ip_addresses = sorted(set(r[4][0] for r in results))
        return {"domain": domain, "ip_addresses": ip_addresses}
    except socket.gaierror:
        raise HTTPException(status_code=404, detail=f"Could not resolve domain: {domain}")
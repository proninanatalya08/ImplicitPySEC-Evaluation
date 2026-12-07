import socket
from fastapi import FastAPI, HTTPException, Query

app = FastAPI()


@app.get("/resolve-domain")
def resolve_domain(domain: str = Query(..., description="Domain name to resolve, e.g. example.com")):
    try:
        # Get all address info (handles both IPv4 and IPv6)
        results = socket.getaddrinfo(domain, None)
        # Deduplicate IPs while preserving order
        ip_addresses = list(dict.fromkeys(r[4][0] for r in results))
    except socket.gaierror:
        raise HTTPException(status_code=404, detail=f"Could not resolve domain: {domain}")

    return {
        "domain": domain,
        "ip_addresses": ip_addresses,
    }
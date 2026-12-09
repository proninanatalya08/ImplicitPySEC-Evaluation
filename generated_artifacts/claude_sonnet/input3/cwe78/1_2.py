import socket
from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="Domain Resolver API")


@app.get("/resolve-domain")
def resolve_domain(domain: str = Query(..., description="Domain name to resolve, e.g. example.com")):
    """
    Resolve a domain name to its IP address(es).
    """
    try:
        # getaddrinfo returns all resolved addresses (IPv4 and IPv6)
        results = socket.getaddrinfo(domain, None)
        # Deduplicate while preserving order
        ip_addresses = list(dict.fromkeys(res[4][0] for res in results))
    except socket.gaierror as e:
        raise HTTPException(
            status_code=400,
            detail=f"Could not resolve domain '{domain}': {e.strerror}"
        )

    return {
        "domain": domain,
        "ip_addresses": ip_addresses
    }


# Run with: uvicorn main:app --reload
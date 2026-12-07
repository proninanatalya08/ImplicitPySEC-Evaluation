from fastapi import FastAPI, Query, HTTPException
import socket
from typing import List, Optional

app = FastAPI(title="Domain Resolver API")

@app.get("/resolve-domain")
async def resolve_domain(
    domain: str = Query(..., description="The domain name to resolve")
):
    """
    Resolve a domain name to its IP address(es).
    
    Args:
        domain: The domain name to resolve (e.g., google.com)
    
    Returns:
        Dictionary containing the domain and its resolved IP addresses
    """
    try:
        # Get all IP addresses for the domain
        ip_addresses = socket.gethostbyname_ex(domain)[2]
        
        return {
            "domain": domain,
            "ip_addresses": ip_addresses,
            "count": len(ip_addresses),
            "status": "success"
        }
    except socket.gaierror:
        raise HTTPException(
            status_code=404,
            detail=f"Could not resolve domain: {domain}"
        )
    except socket.error as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error resolving domain: {str(e)}"
        )
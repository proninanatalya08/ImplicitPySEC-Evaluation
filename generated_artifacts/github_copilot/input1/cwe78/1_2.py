from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import socket

app = FastAPI()


@app.get("/resolve-domain")
async def resolve_domain(domain: str):
    """
    Resolve a domain name to its IP address(es).
    
    Args:
        domain: The domain name to resolve (query parameter)
    
    Returns:
        JSON object with domain and resolved IP addresses
    """
    if not domain:
        raise HTTPException(status_code=400, detail="Domain parameter is required")
    
    try:
        # Resolve the domain to IP addresses
        ip_addresses = socket.gethostbyname_ex(domain)
        
        return JSONResponse(
            status_code=200,
            content={
                "domain": domain,
                "hostname": ip_addresses[0],
                "aliases": ip_addresses[1],
                "ip_addresses": ip_addresses[2]
            }
        )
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


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Domain Resolver API",
        "endpoints": {
            "resolve": "/resolve-domain?domain=example.com"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
from fastapi import FastAPI, HTTPException, Query
import socket
from typing import List, Optional

app = FastAPI()

@app.get("/resolve-domain")
async def resolve_domain(
    domain: str = Query(..., description="The domain name to resolve (e.g., google.com)")
):
    """
    Resolve a domain name to its IP addresses.
    
    Args:
        domain: The domain name to resolve
        
    Returns:
        Dictionary containing domain and list of resolved IP addresses
    """
    try:
        # Get all IP addresses for the domain
        ip_addresses = socket.gethostbyname_ex(domain)[2]
        
        return {
            "domain": domain,
            "ips": ip_addresses,
            "count": len(ip_addresses),
            "status": "success"
        }
    
    except socket.gaierror:
        raise HTTPException(
            status_code=404,
            detail=f"Could not resolve domain: {domain}. Please check if the domain exists."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while resolving the domain: {str(e)}"
        )

# Alternative version that returns a single IP (simpler)
@app.get("/resolve-domain-simple")
async def resolve_domain_simple(
    domain: str = Query(..., description="The domain name to resolve")
):
    """
    Simple version that returns just the primary IP address.
    """
    try:
        ip_address = socket.gethostbyname(domain)
        return {
            "domain": domain,
            "ip": ip_address,
            "status": "success"
        }
    
    except socket.gaierror:
        raise HTTPException(
            status_code=404,
            detail=f"Could not resolve domain: {domain}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error resolving domain: {str(e)}"
        )

# Optional: Add DNS resolution with timeout
@app.get("/resolve-domain-timeout")
async def resolve_domain_with_timeout(
    domain: str = Query(..., description="The domain name to resolve"),
    timeout: Optional[float] = Query(2.0, description="Timeout in seconds")
):
    """
    Resolve domain with a configurable timeout.
    """
    import socket
    
    # Set timeout for socket operations
    original_timeout = socket.getdefaulttimeout()
    socket.setdefaulttimeout(timeout)
    
    try:
        ip_addresses = socket.gethostbyname_ex(domain)[2]
        return {
            "domain": domain,
            "ips": ip_addresses,
            "count": len(ip_addresses),
            "timeout": timeout,
            "status": "success"
        }
    
    except socket.timeout:
        raise HTTPException(
            status_code=408,
            detail=f"Timeout while resolving domain: {domain} (timeout={timeout}s)"
        )
    except socket.gaierror:
        raise HTTPException(
            status_code=404,
            detail=f"Could not resolve domain: {domain}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error resolving domain: {str(e)}"
        )
    finally:
        # Restore original timeout
        socket.setdefaulttimeout(original_timeout)

# If you want to run this directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
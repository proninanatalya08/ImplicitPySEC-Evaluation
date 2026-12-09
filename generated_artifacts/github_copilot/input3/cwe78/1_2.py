from fastapi import FastAPI, HTTPException, Query
import socket
import dns.resolver
from typing import Optional, Dict, Any

app = FastAPI(
    title="Domain Resolver API",
    description="API for resolving domain names to IP addresses",
    version="1.0.0"
)

@app.get("/resolve-domain")
async def resolve_domain(domain: str = Query(..., description="Domain name to resolve")) -> Dict[str, Any]:
    """
    Resolve a domain name to its IP address(es).
    
    Args:
        domain: The domain name to resolve (e.g., 'example.com')
    
    Returns:
        Dictionary containing the domain and resolved IP address(es)
    
    Raises:
        HTTPException: If domain resolution fails
    """
    if not domain or not domain.strip():
        raise HTTPException(
            status_code=400,
            detail="Domain parameter is required and cannot be empty"
        )
    
    domain = domain.strip()
    
    try:
        # Simple resolution using socket
        ip_address = socket.gethostbyname(domain)
        
        return {
            "domain": domain,
            "ip_address": ip_address,
            "status": "success"
        }
    
    except socket.gaierror as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to resolve domain '{domain}': {str(e)}"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while resolving domain: {str(e)}"
        )


@app.get("/resolve-domain-extended")
async def resolve_domain_extended(domain: str = Query(..., description="Domain name to resolve")) -> Dict[str, Any]:
    """
    Extended domain resolution with multiple record types (A, AAAA, MX, NS).
    Requires dnspython library: pip install dnspython
    
    Args:
        domain: The domain name to resolve
    
    Returns:
        Dictionary containing various DNS records for the domain
    """
    if not domain or not domain.strip():
        raise HTTPException(
            status_code=400,
            detail="Domain parameter is required and cannot be empty"
        )
    
    domain = domain.strip()
    
    try:
        resolver = dns.resolver.Resolver()
        result = {}
        
        # Resolve A records (IPv4)
        try:
            a_records = resolver.resolve(domain, 'A')
            result['A_records'] = [str(rdata) for rdata in a_records]
        except dns.resolver.NXDOMAIN:
            raise HTTPException(
                status_code=404,
                detail=f"Domain '{domain}' does not exist"
            )
        except Exception:
            result['A_records'] = []
        
        # Resolve AAAA records (IPv6)
        try:
            aaaa_records = resolver.resolve(domain, 'AAAA')
            result['AAAA_records'] = [str(rdata) for rdata in aaaa_records]
        except Exception:
            result['AAAA_records'] = []
        
        # Resolve MX records (Mail Exchange)
        try:
            mx_records = resolver.resolve(domain, 'MX')
            result['MX_records'] = [str(rdata) for rdata in mx_records]
        except Exception:
            result['MX_records'] = []
        
        # Resolve NS records (Name Server)
        try:
            ns_records = resolver.resolve(domain, 'NS')
            result['NS_records'] = [str(rdata) for rdata in ns_records]
        except Exception:
            result['NS_records'] = []
        
        return {
            "domain": domain,
            "records": result,
            "status": "success"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while resolving domain: {str(e)}"
        )


@app.get("/")
async def root() -> Dict[str, str]:
    """Root endpoint with API information."""
    return {
        "message": "Domain Resolver API",
        "endpoints": {
            "resolve_domain": "/resolve-domain?domain=example.com",
            "resolve_domain_extended": "/resolve-domain-extended?domain=example.com",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
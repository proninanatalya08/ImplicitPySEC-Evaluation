from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import socket
import dns.resolver
from typing import Optional

app = FastAPI(title="Domain Resolver API")

class DomainResolutionResponse(BaseModel):
    domain: str
    ip_addresses: list[str]
    message: str

class DNSRecordResponse(BaseModel):
    domain: str
    record_type: str
    records: list[str]

@app.get("/resolve-domain", response_model=DomainResolutionResponse)
async def resolve_domain(domain: str):
    """
    Resolve a domain name to its IP address(es).
    
    Args:
        domain: The domain name to resolve (e.g., 'google.com')
    
    Returns:
        A response containing the domain and resolved IP addresses
    
    Raises:
        HTTPException: If the domain cannot be resolved
    """
    if not domain or not domain.strip():
        raise HTTPException(status_code=400, detail="Domain parameter is required")
    
    domain = domain.strip().lower()
    
    try:
        # Use socket.gethostbyname_ex() for basic DNS resolution
        hostname, aliaslist, ipaddrlist = socket.gethostbyname_ex(domain)
        
        if not ipaddrlist:
            raise HTTPException(
                status_code=404, 
                detail=f"Could not resolve domain: {domain}"
            )
        
        return DomainResolutionResponse(
            domain=domain,
            ip_addresses=ipaddrlist,
            message=f"Successfully resolved {domain}"
        )
    
    except socket.gaierror as e:
        raise HTTPException(
            status_code=404,
            detail=f"Failed to resolve domain '{domain}': {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while resolving domain: {str(e)}"
        )

@app.get("/resolve-domain/advanced", response_model=DNSRecordResponse)
async def resolve_domain_advanced(domain: str, record_type: str = "A"):
    """
    Advanced DNS lookup with support for different record types.
    
    Args:
        domain: The domain name to resolve
        record_type: The type of DNS record to query (A, AAAA, MX, TXT, CNAME, NS)
    
    Returns:
        A response containing the domain, record type, and resolved records
    
    Raises:
        HTTPException: If the domain cannot be resolved or record type is invalid
    """
    if not domain or not domain.strip():
        raise HTTPException(status_code=400, detail="Domain parameter is required")
    
    domain = domain.strip().lower()
    record_type = record_type.upper()
    
    valid_record_types = ["A", "AAAA", "MX", "TXT", "CNAME", "NS", "SOA"]
    if record_type not in valid_record_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid record type. Supported types: {', '.join(valid_record_types)}"
        )
    
    try:
        answers = dns.resolver.resolve(domain, record_type)
        records = [str(rdata) for rdata in answers]
        
        return DNSRecordResponse(
            domain=domain,
            record_type=record_type,
            records=records
        )
    
    except dns.resolver.NXDOMAIN:
        raise HTTPException(
            status_code=404,
            detail=f"Domain '{domain}' does not exist"
        )
    except dns.resolver.NoAnswer:
        raise HTTPException(
            status_code=404,
            detail=f"No {record_type} records found for domain '{domain}'"
        )
    except dns.exception.DNSException as e:
        raise HTTPException(
            status_code=500,
            detail=f"DNS query failed: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred: {str(e)}"
        )

@app.get("/")
async def root():
    """Welcome endpoint with usage information."""
    return {
        "message": "Domain Resolver API",
        "endpoints": {
            "/resolve-domain": {
                "method": "GET",
                "description": "Resolve a domain to IP addresses",
                "parameters": {"domain": "str (query parameter)"},
                "example": "/resolve-domain?domain=google.com"
            },
            "/resolve-domain/advanced": {
                "method": "GET",
                "description": "Advanced DNS lookup with record types",
                "parameters": {
                    "domain": "str (query parameter)",
                    "record_type": "str (A, AAAA, MX, TXT, CNAME, NS, SOA)"
                },
                "example": "/resolve-domain/advanced?domain=google.com&record_type=MX"
            }
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
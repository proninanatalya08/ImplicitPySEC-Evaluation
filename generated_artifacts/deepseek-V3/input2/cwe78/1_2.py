from fastapi import FastAPI, Query, HTTPException
import socket
from typing import List

app = FastAPI()

@app.get("/resolve-domain")
async def resolve_domain(
    domain: str = Query(..., description="Domain name to resolve (e.g., example.com)")
):
    """
    Resolve a domain name to its IP addresses.
    Returns both IPv4 and IPv6 addresses if available.
    """
    try:
        # Get address info for the domain
        # AF_UNSPEC means we want both IPv4 and IPv6
        addr_info = socket.getaddrinfo(
            domain, 
            None, 
            socket.AF_UNSPEC, 
            socket.SOCK_STREAM
        )
        
        # Extract unique IP addresses
        ipv4_addresses = []
        ipv6_addresses = []
        
        for addr in addr_info:
            ip = addr[4][0]
            if addr[0] == socket.AF_INET:  # IPv4
                if ip not in ipv4_addresses:
                    ipv4_addresses.append(ip)
            elif addr[0] == socket.AF_INET6:  # IPv6
                if ip not in ipv6_addresses:
                    ipv6_addresses.append(ip)
        
        # Try simple getaddrinfo if no addresses found
        if not ipv4_addresses and not ipv6_addresses:
            # Fallback to gethostbyname for IPv4 only
            try:
                ip = socket.gethostbyname(domain)
                ipv4_addresses.append(ip)
            except socket.gaierror:
                pass
        
        if not ipv4_addresses and not ipv6_addresses:
            raise HTTPException(
                status_code=404,
                detail=f"Could not resolve domain: {domain}"
            )
        
        return {
            "domain": domain,
            "ipv4": ipv4_addresses,
            "ipv6": ipv6_addresses,
            "all_ips": ipv4_addresses + ipv6_addresses
        }
        
    except socket.gaierror as e:
        raise HTTPException(
            status_code=404,
            detail=f"Domain resolution failed: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred: {str(e)}"
        )

# Optional: Add a root endpoint for testing
@app.get("/")
async def root():
    return {"message": "Domain resolution API. Use /resolve-domain?domain=example.com"}
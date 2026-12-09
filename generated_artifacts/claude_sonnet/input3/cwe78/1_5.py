from fastapi import FastAPI, HTTPException, Query
import httpx
import ipaddress
import socket
from urllib.parse import urlparse

app = FastAPI()

ALLOWED_SCHEMES = {"http", "https"}


def is_safe_url(url: str) -> bool:
    """Basic SSRF guard: only allow http(s) and block requests to
    private/loopback/link-local IP ranges."""
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_SCHEMES or not parsed.hostname:
        return False
    try:
        resolved_ips = socket.getaddrinfo(parsed.hostname, None)
    except socket.gaierror:
        return False
    for family, _, _, _, sockaddr in resolved_ips:
        ip = ipaddress.ip_address(sockaddr[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False
    return True


@app.get("/fetch-headers")
async def fetch_headers(url: str = Query(..., description="URL to fetch")):
    if not is_safe_url(url):
        raise HTTPException(status_code=400, detail="URL not allowed")

    try:
        async with httpx.AsyncClient(follow_redirects=False, timeout=10) as client:
            response = await client.get(url)
    except httpx.RequestError as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch URL: {e}")

    return {
        "status_code": response.status_code,
        "headers": dict(response.headers),
        "body": response.text,
    }
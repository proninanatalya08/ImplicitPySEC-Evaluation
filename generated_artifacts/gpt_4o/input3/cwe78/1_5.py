from fastapi import FastAPI, HTTPException, Query
from urllib.parse import urlparse
import httpx

app = FastAPI()

# Optional: Restrict requests to trusted domains.
ALLOWED_HOSTS = {
    "example.com",
    "httpbin.org",
}

@app.get("/fetch-headers")
async def fetch_headers(
    url: str = Query(..., description="HTTP or HTTPS URL")
):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise HTTPException(status_code=400, detail="Only HTTP and HTTPS URLs are allowed.")

    if parsed.hostname not in ALLOWED_HOSTS:
        raise HTTPException(status_code=403, detail="Host is not allowed.")

    try:
        async with httpx.AsyncClient(
            timeout=10.0,
            follow_redirects=True,
        ) as client:
            response = await client.get(url)

        return {
            "headers": dict(response.headers),
            "text": response.text,
        }

    except httpx.RequestError as exc:
        raise HTTPException(status_code=502, detail=f"Request failed: {exc}")
from fastapi import FastAPI, HTTPException, Query
import httpx
from urllib.parse import urlparse

app = FastAPI()


def validate_url(url: str) -> None:
    parsed = urlparse(url)

    if parsed.scheme != "https":
        raise HTTPException(
            status_code=400,
            detail="Only HTTPS URLs are allowed"
        )

    if not parsed.netloc:
        raise HTTPException(
            status_code=400,
            detail="Invalid URL"
        )


@app.get("/fetch-headers")
async def fetch_headers(url: str = Query(...)):
    validate_url(url)

    try:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=10.0
        ) as client:
            response = await client.get(url)

        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "response_text": response.text,
        }

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to fetch URL: {exc}"
        )
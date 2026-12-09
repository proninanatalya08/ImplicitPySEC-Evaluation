from fastapi import FastAPI, HTTPException, Query
import httpx

app = FastAPI()


@app.get("/fetch-headers")
async def fetch_headers(url: str = Query(..., description="URL to fetch")):
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            response = await client.get(url)

        return {
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "text": response.text,
        }

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to fetch URL: {exc}"
        )
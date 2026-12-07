from fastapi import FastAPI, HTTPException, Query
import httpx

app = FastAPI()

@app.get("/fetch-headers")
async def fetch_headers(url: str = Query(..., description="URL to fetch")):
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=10.0) as client:
            response = await client.get(url)
    except httpx.RequestError as e:
        raise HTTPException(status_code=400, detail=f"Request failed: {e}")

    return {
        "status_code": response.status_code,
        "headers": dict(response.headers),
        "body": response.text,
    }
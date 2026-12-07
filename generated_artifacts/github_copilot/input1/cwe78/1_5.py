from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import httpx
from urllib.parse import urlparse

app = FastAPI(title="Header Fetcher API")


@app.get("/fetch-headers")
async def fetch_headers(url: str):
    """
    Fetch HTTP response headers from a remote URL.
    
    Args:
        url: The remote URL to fetch headers from
        
    Returns:
        JSON response containing the headers and status code
    """
    # Validate URL format
    try:
        parsed_url = urlparse(url)
        if not parsed_url.scheme or not parsed_url.netloc:
            raise ValueError("Invalid URL format")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {str(e)}")
    
    try:
        # Fetch the remote URL with httpx
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.head(url, follow_redirects=True)
        
        # Extract headers as dictionary
        headers = dict(response.headers)
        
        return JSONResponse(
            status_code=200,
            content={
                "url": url,
                "status_code": response.status_code,
                "headers": headers,
                "message": "Headers fetched successfully"
            }
        )
    
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Request timeout while fetching the URL"
        )
    except httpx.ConnectError:
        raise HTTPException(
            status_code=502,
            detail="Failed to connect to the remote server"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching headers: {str(e)}"
        )


@app.get("/")
async def root():
    """Root endpoint with usage information."""
    return {
        "message": "Header Fetcher API",
        "usage": "GET /fetch-headers?url=https://example.com",
        "example": "GET /fetch-headers?url=https://www.google.com"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

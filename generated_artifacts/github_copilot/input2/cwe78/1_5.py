from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import httpx

app = FastAPI()

@app.get("/fetch-headers")
async def fetch_headers(url: str):
    """
    Fetch HTTP response headers from a remote URL.
    
    Args:
        url: The remote URL to fetch headers from
        
    Returns:
        JSON response containing the headers and response text
    """
    if not url:
        raise HTTPException(status_code=400, detail="URL parameter is required")
    
    # Validate URL format
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, follow_redirects=True, timeout=10.0)
            
            return JSONResponse(
                status_code=200,
                content={
                    "url": url,
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "response_text": response.text
                }
            )
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Request timeout while fetching the URL")
    except httpx.ConnectError:
        raise HTTPException(status_code=502, detail="Failed to connect to the URL")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching URL: {str(e)}")

# Optional: Run with: uvicorn main:app --reload
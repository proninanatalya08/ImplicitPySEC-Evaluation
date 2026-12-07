from fastapi import FastAPI, HTTPException, Query
import httpx
from typing import Optional

app = FastAPI()

@app.get("/fetch-headers")
async def fetch_headers(
    url: str = Query(..., description="The URL to fetch headers from")
):
    """
    Fetch HTTP response headers from a given URL and return them.
    
    Args:
        url: The target URL to fetch headers from
        
    Returns:
        Dictionary containing the response headers and status
    """
    try:
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        # Make the request with timeout
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            response = await client.head(url)
            
            # If HEAD request doesn't return all headers (some servers), fallback to GET
            if not response.headers:
                response = await client.get(url)
            
            # Convert headers to dict
            headers_dict = dict(response.headers)
            
            return {
                "url": str(response.url),
                "status_code": response.status_code,
                "headers": headers_dict
            }
            
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Request timeout - the server took too long to respond"
        )
    except httpx.ConnectError:
        raise HTTPException(
            status_code=400,
            detail=f"Could not connect to URL: {url}"
        )
    except httpx.InvalidURL:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid URL provided: {url}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching headers: {str(e)}"
        )

# Alternative version with more detailed response
@app.get("/fetch-headers-detailed")
async def fetch_headers_detailed(
    url: str = Query(..., description="The URL to fetch headers from"),
    include_body: bool = Query(False, description="Whether to include response body")
):
    """
    Enhanced version that can optionally include response body.
    """
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            method = 'GET' if include_body else 'HEAD'
            response = await client.request(method, url)
            
            result = {
                "url": str(response.url),
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "elapsed": response.elapsed.total_seconds()
            }
            
            if include_body:
                # Limit body size to prevent memory issues
                content = response.text[:10000]  # First 10KB
                result["body_preview"] = content
                if len(response.text) > 10000:
                    result["body_truncated"] = True
                    result["total_body_size"] = len(response.text)
            
            return result
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Request timeout")
    except httpx.ConnectError:
        raise HTTPException(status_code=400, detail=f"Connection error: {url}")
    except httpx.InvalidURL:
        raise HTTPException(status_code=400, detail=f"Invalid URL: {url}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
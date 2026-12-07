from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse
import httpx
import asyncio

app = FastAPI()

@app.get("/fetch-headers")
async def fetch_headers(
    url: str = Query(..., description="The URL to fetch headers from")
):
    """
    Fetch HTTP response headers from a remote URL and return them.
    
    Args:
        url: The target URL to fetch headers from
        
    Returns:
        JSON response containing the status code and headers
    """
    try:
        # Validate URL has a scheme
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Use httpx to make the request
        async with httpx.AsyncClient(
            timeout=10.0,
            follow_redirects=True,
            headers={
                'User-Agent': 'FastAPI-HeaderFetcher/1.0'
            }
        ) as client:
            response = await client.head(url)
            
            # Convert headers to a serializable format
            headers_dict = dict(response.headers)
            
            return JSONResponse(
                content={
                    "url": str(response.url),
                    "status_code": response.status_code,
                    "headers": headers_dict
                },
                status_code=200
            )
            
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Request timeout - the remote server took too long to respond"
        )
    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Failed to connect to the remote server"
        )
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Request error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {str(e)}"
        )
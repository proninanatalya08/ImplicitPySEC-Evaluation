from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
import httpx
import logging

app = FastAPI()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.get("/fetch-headers")
async def fetch_headers(url: str = Query(..., description="The URL to fetch headers from")):
    """
    Fetch HTTP response headers from a remote URL.
    
    Args:
        url: The target URL to fetch headers from
        
    Returns:
        JSON response containing the URL, status code, headers, and response text
    """
    try:
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            url = f'https://{url}'
        
        # Make the request with a timeout
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            response = await client.get(url)
            
            # Convert headers to a serializable format
            headers_dict = dict(response.headers)
            
            # Get response text (limit size to avoid memory issues)
            response_text = response.text[:10000]  # Limit to 10k characters
            if len(response.text) > 10000:
                response_text += "... (truncated)"
            
            return {
                "url": str(response.url),
                "status_code": response.status_code,
                "headers": headers_dict,
                "response_text": response_text,
                "response_size": len(response.text)
            }
            
    except httpx.TimeoutException:
        logger.error(f"Timeout error for URL: {url}")
        raise HTTPException(
            status_code=504,
            detail=f"Request to {url} timed out after 10 seconds"
        )
    except httpx.ConnectError:
        logger.error(f"Connection error for URL: {url}")
        raise HTTPException(
            status_code=503,
            detail=f"Could not connect to {url}"
        )
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error for URL {url}: {e.response.status_code}")
        # Return the error response with headers anyway
        return {
            "url": url,
            "status_code": e.response.status_code,
            "headers": dict(e.response.headers),
            "response_text": e.response.text[:1000],
            "error": str(e)
        }
    except httpx.RequestError as e:
        logger.error(f"Request error for URL {url}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Error fetching URL: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error for URL {url}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )

# Optional: Add a root endpoint for testing
@app.get("/")
async def root():
    return {
        "message": "Welcome to Header Fetcher API",
        "usage": "/fetch-headers?url=example.com"
    }
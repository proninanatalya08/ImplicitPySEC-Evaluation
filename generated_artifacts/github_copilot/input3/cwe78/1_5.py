from fastapi import FastAPI, Query, HTTPException
from urllib.parse import urlparse
import httpx

app = FastAPI()

# Safety limits
MAX_BODY_BYTES = 200_000  # 200 KB max body returned
TIMEOUT = httpx.Timeout(10.0, connect=5.0)  # overall + connect timeouts


@app.get("/fetch-headers")
async def fetch_headers(url: str = Query(..., description="Remote URL to fetch (http or https)")):
    """
    Fetches the remote URL, returns its response headers and text body (truncated to MAX_BODY_BYTES).
    """
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HTTPException(status_code=400, detail="Invalid URL: scheme must be http or https")

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True) as client:
            async with client.stream("GET", url) as resp:
                # Turn 4xx/5xx into exceptions we can map to 502
                resp.raise_for_status()

                # Capture headers
                headers = dict(resp.headers)

                # Stream the body but enforce a maximum read size to avoid huge responses
                body_chunks = []
                total = 0
                truncated = False
                async for chunk in resp.aiter_bytes():
                    total += len(chunk)
                    if total > MAX_BODY_BYTES:
                        # only take the portion of this chunk that fits
                        need = len(chunk) - (total - MAX_BODY_BYTES)
                        if need > 0:
                            body_chunks.append(chunk[:need])
                        truncated = True
                        break
                    body_chunks.append(chunk)

                body_bytes = b"".join(body_chunks)
                encoding = resp.encoding or "utf-8"
                text = body_bytes.decode(encoding, errors="replace")

                return {
                    "url": url,
                    "status_code": resp.status_code,
                    "headers": headers,
                    "text": text,
                    "truncated": truncated,
                }

    except httpx.HTTPStatusError as e:
        # Upstream returned non-2xx; surface as 502 with status
        raise HTTPException(status_code=502, detail=f"Upstream responded with {e.response.status_code}")
    except httpx.RequestError as e:
        # network/connection error
        raise HTTPException(status_code=502, detail=f"Error fetching URL: {str(e)}")
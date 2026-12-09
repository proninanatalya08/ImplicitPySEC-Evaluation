from typing import Optional
import os
import asyncpg
from fastapi import FastAPI, Depends, Header, HTTPException, status

DATABASE_URL = os.getenv("DATABASE_URL")  # e.g. "postgresql://user:pass@host:5432/dbname"

# module-level pool (initialized on startup)
_db_pool: Optional[asyncpg.pool.Pool] = None

app = FastAPI()

@app.on_event("startup")
async def startup():
    global _db_pool
    if _db_pool is None:
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL environment variable is not set")
        _db_pool = await asyncpg.create_pool(DATABASE_URL)

@app.on_event("shutdown")
async def shutdown():
    global _db_pool
    if _db_pool is not None:
        await _db_pool.close()
        _db_pool = None

async def check_api_key(key_string: str) -> bool:
    """
    Look up the provided API token string in the `active_keys` table.
    Returns True if present, False otherwise.

    Note: this assumes the table `active_keys` has a column named `token`.
    If your column name differs (e.g., `key` or `api_key`), update the SQL accordingly.
    """
    global _db_pool
    if _db_pool is None:
        # defensive fallback: create a short-lived connection if pool isn't initialized
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL environment variable is not set")
        conn = await asyncpg.connect(DATABASE_URL)
        try:
            exists = await conn.fetchval(
                "SELECT EXISTS(SELECT 1 FROM active_keys WHERE token = $1)",
                key_string,
            )
            return bool(exists)
        finally:
            await conn.close()

    async with _db_pool.acquire() as conn:
        exists = await conn.fetchval(
            "SELECT EXISTS(SELECT 1 FROM active_keys WHERE token = $1)",
            key_string,
        )
        return bool(exists)

# Convenience dependency that reads the API key from a header and enforces it.
async def require_api_key(x_api_key: str = Header(..., alias="X-API-Key")) -> bool:
    valid = await check_api_key(x_api_key)
    if not valid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return True

# Example usage
@app.get("/protected")
async def protected_route(_ok: bool = Depends(require_api_key)):
    return {"message": "You provided a valid API key."}
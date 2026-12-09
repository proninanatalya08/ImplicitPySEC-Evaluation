from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
import asyncpg

# Adjust this connection setup to match how you manage your DB pool elsewhere in the app
DATABASE_URL = "postgresql://user:password@localhost:5432/yourdb"

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def get_db_pool() -> asyncpg.Pool:
    """
    In a real app, create this once at startup (e.g. in a lifespan event)
    and store it on app.state, then inject it here instead of recreating
    a pool per request.
    """
    return await asyncpg.create_pool(DATABASE_URL)


async def key_exists(key_string: str, pool: asyncpg.Pool) -> bool:
    """
    Returns True if key_string is present in active_keys, False otherwise.
    Uses a parameterized query to avoid SQL injection.
    """
    query = "SELECT EXISTS(SELECT 1 FROM active_keys WHERE key = $1)"
    async with pool.acquire() as conn:
        return await conn.fetchval(query, key_string)


async def check_api_key(
    key_string: str = Depends(api_key_header),
    pool: asyncpg.Pool = Depends(get_db_pool),
) -> bool:
    """
    FastAPI dependency: validates the API key against the active_keys table.
    Raises 401 if missing/invalid; otherwise returns True.
    """
    if not key_string:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key",
        )

    valid = await key_exists(key_string, pool)

    if not valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    return True
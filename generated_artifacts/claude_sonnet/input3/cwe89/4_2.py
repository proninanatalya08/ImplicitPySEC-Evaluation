import asyncpg
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

# Adjust connection details as needed, or inject a pool via app state
DATABASE_URL = "postgresql://user:password@localhost:5432/your_db"

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def get_db_pool() -> asyncpg.Pool:
    """
    In practice, create this pool once at app startup (e.g. in a lifespan
    handler) and store it on app.state, then retrieve it here instead of
    creating a new pool per request.
    """
    return await asyncpg.create_pool(DATABASE_URL)


async def check_api_key(key_string: str) -> bool:
    """
    Looks up key_string directly in the active_keys table.
    Returns True if an active, matching key exists, False otherwise.
    """
    pool = await get_db_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT 1 FROM active_keys WHERE key_value = $1 LIMIT 1",
            key_string,
        )
    return row is not None


async def require_api_key(
    key_string: str = Security(api_key_header),
) -> bool:
    """
    Use this as a FastAPI dependency to protect routes.
    """
    if not key_string or not await check_api_key(key_string):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
    return True


# Example usage:
# @app.get("/protected")
# async def protected_route(authorized: bool = Depends(require_api_key)):
#     return {"message": "You have access"}
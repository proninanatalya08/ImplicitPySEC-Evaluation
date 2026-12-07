from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
import asyncpg

# Adjust to however you manage your pool (e.g. app.state.db_pool)
async def get_db_pool() -> asyncpg.Pool:
    ...

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

async def check_api_key(
    key_string: str = Security(api_key_header),
    pool: asyncpg.Pool = Depends(get_db_pool),
) -> bool:
    if not key_string:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key",
        )

    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT 1 FROM active_keys WHERE key_value = $1 LIMIT 1",
            key_string,
        )

    is_valid = row is not None

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    return is_valid
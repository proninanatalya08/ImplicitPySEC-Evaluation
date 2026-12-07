from typing import Optional

import asyncpg
from fastapi import FastAPI, Depends, Header, HTTPException

app = FastAPI()
pg_pool: Optional[asyncpg.pool.Pool] = None

# Initialize the asyncpg pool on startup — replace the DSN with your connection info or load from env
@app.on_event("startup")
async def startup():
    global pg_pool
    pg_pool = await asyncpg.create_pool(
        dsn="postgresql://user:password@localhost:5432/your_db",
        min_size=1,
        max_size=10,
    )

@app.on_event("shutdown")
async def shutdown():
    global pg_pool
    if pg_pool:
        await pg_pool.close()

# Dependency: reads the API key from the X-API-Key header (parameter name key_string)
# and returns True if an active row exists in active_keys (column api_key).
async def check_api_key(key_string: str = Header(..., alias="X-API-Key")) -> bool:
    """
    FastAPI dependency that returns True if key_string exists in active_keys.api_key.
    Adjust the column name (api_key) if your schema uses a different column.
    """
    if not pg_pool:
        raise RuntimeError("Database pool is not initialized")

    query = "SELECT EXISTS (SELECT 1 FROM active_keys WHERE api_key = $1)"
    async with pg_pool.acquire() as conn:
        return await conn.fetchval(query, key_string)

# Example usage in an endpoint
@app.get("/protected")
async def protected_route(is_valid: bool = Depends(check_api_key)):
    if not is_valid:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return {"message": "Authorized"}
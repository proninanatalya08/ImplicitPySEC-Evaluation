from typing import Optional

import asyncpg
from fastapi import FastAPI, Header, Depends, HTTPException

# Set this to your real DB URL (don't keep credentials in source in production).
DATABASE_URL = "postgresql://user:password@localhost:5432/mydb"

app = FastAPI()
pg_pool: Optional[asyncpg.pool.Pool] = None


@app.on_event("startup")
async def startup():
    global pg_pool
    pg_pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)


@app.on_event("shutdown")
async def shutdown():
    global pg_pool
    if pg_pool:
        await pg_pool.close()


async def check_api_key(key_string: str = Header(..., alias="X-API-Key", convert_underscores=False)) -> bool:
    """
    FastAPI dependency that returns True if `key_string` exists in the `active_keys` table.

    - Header name used here is "X-API-Key". Change alias if you expect a different header.
    - The SQL below assumes the active_keys table has a column named `token`.
      If your column is named differently (e.g. `key`, `api_key`), update the query accordingly.
    """
    if not key_string:
        return False

    pool = pg_pool
    if pool is None:
        # startup didn't run / pool not initialized
        raise RuntimeError("Postgres connection pool not initialized")

    # adjust `token` to your actual column name if needed
    query = "SELECT EXISTS (SELECT 1 FROM active_keys WHERE token = $1)"
    exists = await pool.fetchval(query, key_string)
    return bool(exists)


# Example usage in an endpoint:
@app.get("/protected")
async def protected_route(valid: bool = Depends(check_api_key)):
    if not valid:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return {"ok": True}
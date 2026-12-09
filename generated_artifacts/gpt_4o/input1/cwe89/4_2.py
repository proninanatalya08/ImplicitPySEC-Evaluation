from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import text
from typing import AsyncGenerator

# -------------------------
# Database setup
# -------------------------
DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/mydb"

engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

# -------------------------
# App
# -------------------------
app = FastAPI()

# -------------------------
# DB dependency
# -------------------------
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session

# -------------------------
# API key checker dependency
# -------------------------
async def check_api_key(
    key_string: str,
    db: AsyncSession = Depends(get_db)
) -> bool:
    query = text("SELECT 1 FROM active_keys WHERE key = :key LIMIT 1")
    result = await db.execute(query, {"key": key_string})
    return result.first() is not None

# -------------------------
# Example protected route
# -------------------------
@app.get("/protected")
async def protected_route(
    api_key_valid: bool = Depends(check_api_key)
):
    if not api_key_valid:
        raise HTTPException(status_code=401, detail="Invalid API key")

    return {"message": "Access granted"}
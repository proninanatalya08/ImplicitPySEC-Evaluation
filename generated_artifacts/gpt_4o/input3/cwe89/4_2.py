from fastapi import FastAPI, Depends, Security, HTTPException
from fastapi.security import APIKeyHeader
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)

# PostgreSQL connection
DATABASE_URL = "postgresql+asyncpg://user:password@localhost/mydatabase"

engine = create_async_engine(DATABASE_URL)

SessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
)

app = FastAPI()

api_key_header = APIKeyHeader(name="X-API-Key")


# Database dependency
async def get_db():
    async with SessionLocal() as session:
        yield session


# API key checker dependency
async def check_api_key(
    key_string: str = Security(api_key_header),
    db: AsyncSession = Depends(get_db),
) -> bool:
    query = text("""
        SELECT EXISTS (
            SELECT 1
            FROM active_keys
            WHERE api_key = :key_string
        )
    """)

    result = await db.execute(
        query,
        {"key_string": key_string}
    )

    key_exists = result.scalar()

    if not key_exists:
        raise HTTPException(
            status_code=403,
            detail="Invalid API key"
        )

    return True


# Protected endpoint
@app.get("/protected")
async def protected_route(
    authorized: bool = Depends(check_api_key),
):
    return {
        "message": "API key accepted",
        "authorized": authorized
    }
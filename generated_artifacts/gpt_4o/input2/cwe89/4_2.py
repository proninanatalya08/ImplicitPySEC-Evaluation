from fastapi import FastAPI, Depends, Header, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)

# PostgreSQL connection
DATABASE_URL = "postgresql+asyncpg://user:password@localhost/database"

engine = create_async_engine(DATABASE_URL)

SessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
)


app = FastAPI()


# Database dependency
async def get_db():
    async with SessionLocal() as session:
        yield session


# API key checker dependency function
async def check_api_key(
    key_string: str,
    db: AsyncSession,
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
        {"key_string": key_string},
    )

    return result.scalar()


# FastAPI authentication dependency
async def require_api_key(
    x_api_key: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    is_valid = await check_api_key(x_api_key, db)

    if not is_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key",
        )

    return True


# Protected endpoint
@app.get("/protected")
async def protected_route(
    _: bool = Depends(require_api_key),
):
    return {
        "message": "API key accepted"
    }
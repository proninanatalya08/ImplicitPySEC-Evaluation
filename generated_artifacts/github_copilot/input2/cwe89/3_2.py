from typing import List, Optional

from fastapi import FastAPI, Depends, Query
from pydantic import BaseModel
from sqlalchemy import Integer, String, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base, mapped_column

DATABASE_URL = "sqlite+aiosqlite:///./test.db"  # change to your DB e.g. "postgresql+asyncpg://user:pass@host/db"

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = mapped_column(Integer, primary_key=True, autoincrement=True)
    username = mapped_column(String(100), nullable=False, unique=True)
    full_name = mapped_column(String(200), nullable=True)

class UserOut(BaseModel):
    id: int
    username: str
    full_name: Optional[str] = None

    class Config:
        orm_mode = True

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

app = FastAPI(title="User search example")

async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session

@app.on_event("startup")
async def on_startup():
    # create tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/search-users", response_model=List[UserOut])
async def search_users(
    search_term: str = Query(..., min_length=1, description="Partial username to search for"),
    db: AsyncSession = Depends(get_db),
):
    """
    Case-insensitive partial match of `username`.
    Uses SQLAlchemy's `ilike` which maps to ILIKE on Postgres and a case-insensitive LIKE on other DBs.
    """
    # Use ilike for case-insensitive partial matching
    stmt = select(User).where(User.username.ilike(f"%{search_term}%")).limit(200)
    result = await db.execute(stmt)
    users = result.scalars().all()
    return users
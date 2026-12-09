from fastapi import FastAPI, Depends, Query
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from typing import List
from pydantic import BaseModel

# --- Database setup (adjust connection string for your DB) ---
DATABASE_URL = "sqlite:///./users.db"  # e.g. "postgresql://user:pass@host/dbname"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String)


# --- Pydantic response model ---
class UserOut(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True  # (orm_mode in Pydantic v1)


app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def escape_like(value: str) -> str:
    """Escape LIKE wildcard characters so user input is treated literally."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@app.get("/search-users", response_model=List[UserOut])
def search_users(
    search_term: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Find all users whose usernames partially match `search_term`.
    Case-insensitive, uses a parameterized LIKE query (SQL-injection safe).
    """
    escaped = escape_like(search_term)
    pattern = f"%{escaped}%"

    users = (
        db.query(User)
        .filter(User.username.ilike(pattern, escape="\\"))
        .limit(limit)
        .all()
    )
    return users
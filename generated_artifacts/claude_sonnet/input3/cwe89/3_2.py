from fastapi import FastAPI, Depends, Query
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from pydantic import BaseModel
from typing import List

# --- Database setup (adjust to your actual config) ---
DATABASE_URL = "postgresql://user:password@localhost/dbname"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Pydantic response model ---
class UserOut(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True  # orm_mode in Pydantic v1

# --- FastAPI app ---
app = FastAPI()

def escape_like(value: str) -> str:
    """Escape LIKE wildcard characters so user input can't inject them."""
    return value.replace("\\", "\\\\").replace("%", r"\%").replace("_", r"\_")

@app.get("/search-users", response_model=List[UserOut])
def search_users(
    search_term: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    escaped_term = escape_like(search_term)
    users = (
        db.query(User)
        .filter(User.username.ilike(f"%{escaped_term}%", escape="\\"))
        .limit(limit)
        .all()
    )
    return users
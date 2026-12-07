from typing import List, Optional

from fastapi import FastAPI, Depends, Query
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# ---- Configuration ----
DATABASE_URL = "sqlite:///./test.db"  # change to your DB URL (postgresql://user:pass@host/db)
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

# ---- Models ----
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=True)

# ---- Pydantic schema ----
class UserOut(BaseModel):
    id: int
    username: str
    full_name: Optional[str] = None

    class Config:
        orm_mode = True

# ---- DB helpers ----
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---- App & Endpoint ----
app = FastAPI(title="User search example")

@app.get("/search-users", response_model=List[UserOut])
def search_users(
    search_term: str = Query(..., min_length=1, description="Partial username to search for"),
    limit: int = Query(50, ge=1, le=200, description="Maximum number of results to return"),
    db: Session = Depends(get_db),
):
    """
    Find users whose username partially matches `search_term` (case-insensitive).
    """
    pattern = f"%{search_term}%"
    # Use ilike for case-insensitive partial match (SQLAlchemy will translate to the DB's appropriate operator)
    results = db.query(User).filter(User.username.ilike(pattern)).limit(limit).all()
    return results

# ---- Optional: create tables and seed sample data for testing ----
def init_db_and_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            sample = [
                User(username="alice", full_name="Alice Doe"),
                User(username="ally", full_name="Ally Smith"),
                User(username="bob", full_name="Bob Jones"),
                User(username="robert", full_name="Robert Brown"),
                User(username="charlie", full_name="Charlie Black"),
            ]
            db.add_all(sample)
            db.commit()
    finally:
        db.close()

init_db_and_seed()
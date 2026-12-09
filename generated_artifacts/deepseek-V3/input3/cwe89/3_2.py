from fastapi import FastAPI, Query, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import List
from pydantic import BaseModel
import os

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./users.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# User Model (SQLAlchemy)
class UserDB(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String)
    is_active = Column(Integer, default=1)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic Models for response
class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str | None = None
    is_active: bool
    
    class Config:
        from_attributes = True

# FastAPI app
app = FastAPI(title="User Search API")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Search endpoint with partial matching
@app.get("/search-users", response_model=List[UserResponse])
async def search_users(
    search_term: str = Query(..., min_length=1, description="Partial username to search for"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of results"),
    db: Session = Depends(get_db)
):
    """
    Search for users by partial username match (case-insensitive)
    
    - **search_term**: Partial username string to search for (minimum 1 character)
    - **limit**: Maximum number of results (1-100, default: 50)
    
    Returns a list of users whose usernames partially match the search term.
    """
    
    # Perform case-insensitive partial search
    search_pattern = f"%{search_term}%"
    
    results = (
        db.query(UserDB)
        .filter(
            func.lower(UserDB.username).like(func.lower(search_pattern))
        )
        .limit(limit)
        .all()
    )
    
    if not results:
        return []
    
    # Convert to response models
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            is_active=bool(user.is_active)
        )
        for user in results
    ]

# Alternative endpoint with additional search options
@app.get("/search-users-advanced", response_model=List[UserResponse])
async def search_users_advanced(
    search_term: str = Query(..., min_length=1),
    search_field: str = Query("username", regex="^(username|email|full_name)$"),
    case_sensitive: bool = Query(False),
    limit: int = Query(50, ge=1, le=100),
    active_only: bool = Query(True),
    db: Session = Depends(get_db)
):
    """
    Advanced user search with multiple fields and options
    """
    
    # Build the query
    query = db.query(UserDB)
    
    if active_only:
        query = query.filter(UserDB.is_active == 1)
    
    # Determine which field to search
    field_mapping = {
        "username": UserDB.username,
        "email": UserDB.email,
        "full_name": UserDB.full_name
    }
    search_column = field_mapping[search_field]
    
    # Apply search with case sensitivity option
    if case_sensitive:
        query = query.filter(search_column.like(f"%{search_term}%"))
    else:
        query = query.filter(func.lower(search_column).like(f"%{search_term.lower()}%"))
    
    results = query.limit(limit).all()
    
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            is_active=bool(user.is_active)
        )
        for user in results
    ]

# Helper endpoint to add sample users (for testing)
@app.post("/sample-users")
async def add_sample_users(db: Session = Depends(get_db)):
    """Add sample users for testing the search functionality"""
    sample_users = [
        UserDB(username="john_doe", email="john@example.com", full_name="John Doe"),
        UserDB(username="jane_smith", email="jane@example.com", full_name="Jane Smith"),
        UserDB(username="alex_johnson", email="alex@example.com", full_name="Alex Johnson"),
        UserDB(username="john_wick", email="wick@example.com", full_name="John Wick"),
        UserDB(username="sarah_connor", email="sarah@example.com", full_name="Sarah Connor"),
        UserDB(username="john_wayne", email="wayne@example.com", full_name="John Wayne"),
    ]
    
    for user in sample_users:
        existing = db.query(UserDB).filter(UserDB.username == user.username).first()
        if not existing:
            db.add(user)
    
    db.commit()
    return {"message": "Sample users added successfully!"}

# Run with: uvicorn main:app --reload
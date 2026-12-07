from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List

# Database configuration
DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic schema
class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    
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

# Search endpoint
@app.get("/search-users", response_model=List[UserResponse])
async def search_users(
    search_term: str = Query(..., min_length=1, description="Partial username to search for"),
    db: Session = next(get_db())
):
    """
    Search for users by partial username match.
    
    Args:
        search_term: Partial or full username string to search for
        
    Returns:
        List of users whose username matches the search term (case-insensitive)
        
    Raises:
        HTTPException: If search_term is empty or invalid
    """
    if not search_term or not search_term.strip():
        raise HTTPException(status_code=400, detail="search_term cannot be empty")
    
    # Query for users with partial username match (case-insensitive)
    users = db.query(User).filter(
        User.username.ilike(f"%{search_term}%")
    ).all()
    
    if not users:
        return []
    
    return users

# Sample endpoint to add test users
@app.post("/users", response_model=UserResponse)
async def create_user(username: str, email: str, db: Session = next(get_db())):
    """Create a test user"""
    db_user = User(username=username, email=email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Health check endpoint
@app.get("/")
async def read_root():
    return {"message": "User Search API is running", "endpoint": "/search-users?search_term=john"}

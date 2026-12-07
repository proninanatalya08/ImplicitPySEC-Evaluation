from fastapi import FastAPI, Query, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import List, Optional
from pydantic import BaseModel
import os

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./users.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQLAlchemy Model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False, index=True)
    email = Column(String, nullable=False)
    full_name = Column(String)

# Pydantic Models
class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    
    class Config:
        from_attributes = True

# Create tables
Base.metadata.create_all(bind=engine)

# FastAPI app
app = FastAPI(title="User Search API")

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/search-users", response_model=List[UserResponse])
async def search_users(
    search_term: str = Query(..., min_length=1, max_length=100, description="Partial username to search for"),
    limit: int = Query(50, ge=1, le=200, description="Maximum number of results to return"),
    db: Session = Depends(get_db)
):
    """
    Search for users by partial username match.
    
    - **search_term**: The partial username string to search for (case-insensitive)
    - **limit**: Maximum number of results (default: 50, max: 200)
    
    Returns a list of users whose usernames partially match the search term.
    """
    try:
        # Case-insensitive partial match using ILIKE for PostgreSQL or LIKE for SQLite
        # This example works with SQLite, PostgreSQL, and MySQL
        if "sqlite" in DATABASE_URL:
            # SQLite uses LIKE with case-insensitive by default for ASCII
            # but we'll make it explicitly case-insensitive with COLLATE NOCASE
            users = db.query(User).filter(
                User.username.ilike(f"%{search_term}%")  # SQLAlchemy ilike works across DBs
            ).limit(limit).all()
        else:
            # For PostgreSQL, MySQL, etc.
            users = db.query(User).filter(
                User.username.ilike(f"%{search_term}%")
            ).limit(limit).all()
        
        if not users:
            # Return empty list instead of 404 for no results
            return []
        
        return users
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

# Optional: Endpoint to seed some test data
@app.post("/seed-test-users")
async def seed_users(db: Session = Depends(get_db)):
    """Add test users for development purposes"""
    test_users = [
        User(username="john_doe", email="john@example.com", full_name="John Doe"),
        User(username="jane_smith", email="jane@example.com", full_name="Jane Smith"),
        User(username="alice_wonder", email="alice@example.com", full_name="Alice Wonder"),
        User(username="bob_marley", email="bob@example.com", full_name="Bob Marley"),
        User(username="charlie_brown", email="charlie@example.com", full_name="Charlie Brown"),
        User(username="diana_prince", email="diana@example.com", full_name="Diana Prince"),
    ]
    
    for user in test_users:
        existing = db.query(User).filter(User.username == user.username).first()
        if not existing:
            db.add(user)
    
    db.commit()
    return {"message": f"Test users seeded successfully"}

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
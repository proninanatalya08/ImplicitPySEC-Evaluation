"""
Single-file FastAPI application with user search endpoint
Run with: uvicorn main:app --reload
"""

from fastapi import FastAPI, Query, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional
import os

# ==================== DATABASE SETUP ====================
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./users.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ==================== MODELS ====================
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True, nullable=False)
    email = Column(String, unique=True, index=True)
    full_name = Column(String, nullable=True)

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    
    class Config:
        from_attributes = True

# ==================== FASTAPI APP ====================
app = FastAPI(
    title="User Search API",
    description="API for searching users by partial username",
    version="1.0.0"
)

# ==================== DEPENDENCIES ====================
def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==================== DATABASE INITIALIZATION ====================
@app.on_event("startup")
def init_database():
    """Create tables and seed sample data on startup"""
    Base.metadata.create_all(bind=engine)
    
    # Seed sample data if table is empty
    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            sample_users = [
                User(username="john_doe", email="john@example.com", full_name="John Doe"),
                User(username="jane_smith", email="jane@example.com", full_name="Jane Smith"),
                User(username="bob_johnson", email="bob@example.com", full_name="Bob Johnson"),
                User(username="alice_wonder", email="alice@example.com", full_name="Alice Wonder"),
                User(username="charlie_brown", email="charlie@example.com", full_name="Charlie Brown"),
                User(username="diana_prince", email="diana@example.com", full_name="Diana Prince"),
                User(username="bruce_wayne", email="bruce@example.com", full_name="Bruce Wayne"),
                User(username="clark_kent", email="clark@example.com", full_name="Clark Kent"),
                User(username="peter_parker", email="peter@example.com", full_name="Peter Parker"),
                User(username="tony_stark", email="tony@example.com", full_name="Tony Stark"),
            ]
            for user in sample_users:
                db.add(user)
            db.commit()
            print(f"? Seeded {len(sample_users)} sample users")
    finally:
        db.close()

# ==================== ENDPOINTS ====================
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "User Search API",
        "endpoints": {
            "/search-users": "Search users by partial username",
            "/docs": "Interactive API documentation",
            "/redoc": "Alternative API documentation"
        }
    }

@app.get("/search-users", response_model=List[UserResponse], tags=["Search"])
async def search_users(
    search_term: str = Query(
        ..., 
        min_length=1, 
        max_length=100,
        description="Partial or full username to search for (case-insensitive)"
    ),
    limit: int = Query(
        50, 
        ge=1, 
        le=100,
        description="Maximum number of results to return"
    ),
    db: Session = Depends(get_db)
):
    """
    Search for users by partial username match.
    
    - **search_term**: Any partial string to match against usernames
    - **limit**: Control how many results to return (1-100)
    
    Returns a list of matching users with their details.
    """
    # Case-insensitive partial search using SQLite's LOWER and CONTAINS
    # This works across SQLite, PostgreSQL, and MySQL
    query = db.query(User).filter(
        func.lower(User.username).contains(search_term.lower())
    )
    
    results = query.limit(limit).all()
    
    if not results:
        raise HTTPException(
            status_code=404, 
            detail=f"No users found matching '{search_term}'"
        )
    
    return results

@app.get("/search-users-advanced", response_model=List[UserResponse], tags=["Search"])
async def search_users_advanced(
    search_term: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(50, ge=1, le=100),
    case_sensitive: bool = Query(False, description="Enable case-sensitive search"),
    search_field: str = Query(
        "username", 
        regex="^(username|email|full_name)$",
        description="Field to search in (username, email, or full_name)"
    ),
    db: Session = Depends(get_db)
):
    """
    Advanced search with additional options.
    
    - **search_term**: String to search for
    - **limit**: Maximum results (1-100)
    - **case_sensitive**: Toggle case sensitivity
    - **search_field**: Which field to search (username, email, or full_name)
    """
    # Get the column to search
    column = getattr(User, search_field)
    
    if case_sensitive:
        # Case-sensitive search
        query = db.query(User).filter(column.contains(search_term))
    else:
        # Case-insensitive search
        query = db.query(User).filter(
            func.lower(column).contains(search_term.lower())
        )
    
    results = query.limit(limit).all()
    
    if not results:
        raise HTTPException(
            status_code=404, 
            detail=f"No users found matching '{search_term}' in {search_field}"
        )
    
    return results

@app.get("/users", response_model=List[UserResponse], tags=["Users"])
async def get_all_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    db: Session = Depends(get_db)
):
    """Get all users with pagination"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
async def get_user_by_id(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"User with ID {user_id} not found")
    return user

@app.post("/users", response_model=UserResponse, tags=["Users"])
async def create_user(
    username: str = Query(..., min_length=3, max_length=50),
    email: str = Query(..., regex=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"),
    full_name: Optional[str] = Query(None, max_length=100),
    db: Session = Depends(get_db)
):
    """Create a new user"""
    # Check if username already exists
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Check if email already exists
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    new_user = User(username=username, email=email, full_name=full_name)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user

@app.delete("/users/{user_id}", tags=["Users"])
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Delete a user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"User with ID {user_id} not found")
    
    db.delete(user)
    db.commit()
    
    return {"message": f"User {user_id} deleted successfully"}

# ==================== HEALTH CHECK ====================
@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "database": "connected"}

# ==================== RUN APPLICATION ====================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
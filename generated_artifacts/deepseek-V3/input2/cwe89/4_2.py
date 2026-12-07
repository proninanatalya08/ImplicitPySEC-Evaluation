from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from sqlalchemy import create_engine, Column, String, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import os

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/dbname")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Define the active_keys table model
class ActiveKey(Base):
    __tablename__ = "active_keys"
    
    id = Column(String, primary_key=True, index=True)
    key_string = Column(String, unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)

# Security header
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Main dependency function
async def check_api_key(
    key_string: str = Depends(api_key_header),
    db: Session = Depends(get_db)
) -> bool:
    """
    Check if the provided API key exists and is active in the database.
    
    Args:
        key_string: The API key from the request header
        db: Database session
    
    Returns:
        bool: True if the key is valid and active, False otherwise
    
    Raises:
        HTTPException: If the key is missing or invalid
    """
    if not key_string:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is missing",
            headers={"WWW-Authenticate": "API-Key"},
        )
    
    # Query the database for the key
    db_key = db.query(ActiveKey).filter(
        ActiveKey.key_string == key_string,
        ActiveKey.is_active == True
    ).first()
    
    # Check if key exists and is not expired
    if not db_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API key",
            headers={"WWW-Authenticate": "API-Key"},
        )
    
    # Check expiration if set
    if db_key.expires_at and db_key.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key has expired",
            headers={"WWW-Authenticate": "API-Key"},
        )
    
    return True

# Alternative version that returns boolean without raising exceptions
async def check_api_key_boolean(
    key_string: str = Depends(api_key_header),
    db: Session = Depends(get_db)
) -> bool:
    """
    Check if the provided API key exists and is active in the database.
    Returns boolean without raising exceptions.
    
    Args:
        key_string: The API key from the request header
        db: Database session
    
    Returns:
        bool: True if the key is valid and active, False otherwise
    """
    if not key_string:
        return False
    
    # Query the database for the key
    db_key = db.query(ActiveKey).filter(
        ActiveKey.key_string == key_string,
        ActiveKey.is_active == True
    ).first()
    
    # Check if key exists and is not expired
    if not db_key:
        return False
    
    # Check expiration if set
    if db_key.expires_at and db_key.expires_at < datetime.utcnow():
        return False
    
    return True

# Usage example in a route
from fastapi import FastAPI

app = FastAPI()

@app.get("/protected")
async def protected_route(
    is_valid: bool = Depends(check_api_key)
):
    """
    Protected endpoint that requires valid API key.
    """
    return {"message": "You have access!"}

# Route using boolean version
@app.get("/protected-boolean")
async def protected_route_boolean(
    is_valid: bool = Depends(check_api_key_boolean)
):
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    return {"message": "You have access!"}
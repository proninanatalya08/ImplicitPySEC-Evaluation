from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
import os
from typing import Optional

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/dbname")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# API Key header configuration
API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# The main API key check function
def check_api_key(
    api_key: str,
    db: Session = Depends(get_db)
) -> bool:
    """
    Check if the provided API token exists in the active_keys table.
    
    Args:
        api_key: The API token string to validate
        db: Database session (injected)
    
    Returns:
        bool: True if the key exists and is active, False otherwise
    """
    if not api_key:
        return False
    
    try:
        # Query the database to check if the key exists
        query = text("""
            SELECT EXISTS(
                SELECT 1 
                FROM active_keys 
                WHERE key_string = :api_key 
                AND (expires_at IS NULL OR expires_at > NOW())
            ) as key_exists
        """)
        
        result = db.execute(query, {"api_key": api_key}).scalar()
        return bool(result)
        
    except Exception as e:
        # Log the error but return False to avoid exposing database issues
        print(f"Database error checking API key: {e}")
        return False

# Alternative: Dependency for FastAPI route protection
async def validate_api_key(
    api_key: str = Security(API_KEY_HEADER),
    db: Session = Depends(get_db)
) -> bool:
    """
    FastAPI dependency that validates the API key and raises HTTP 401 if invalid.
    Use this as a dependency in your routes.
    """
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API key missing",
            headers={"WWW-Authenticate": "Api-Key"}
        )
    
    if not check_api_key(api_key, db):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired API key",
            headers={"WWW-Authenticate": "Api-Key"}
        )
    
    return True

# Example usage in a FastAPI app
app = FastAPI()

@app.get("/protected")
async def protected_route(
    is_valid: bool = Depends(validate_api_key)
):
    return {"message": "You have access!"}

# Example of using the simple boolean check
@app.get("/check-access")
async def check_access(
    api_key: str = Security(API_KEY_HEADER),
    db: Session = Depends(get_db)
):
    is_valid = check_api_key(api_key, db)
    return {"has_access": is_valid}
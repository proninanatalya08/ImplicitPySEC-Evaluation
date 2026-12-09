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

# Security scheme
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def get_db():
    """Database dependency to get a session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def check_api_key(
    key_string: str = Depends(api_key_header),
    db: Session = Depends(get_db)
) -> bool:
    """
    FastAPI dependency that validates an API key against the database.
    Returns True if the key exists and is active, False otherwise.
    """
    if key_string is None:
        return False
    
    try:
        # Query the database for the key
        active_key = db.query(ActiveKey).filter(
            ActiveKey.key_string == key_string,
            ActiveKey.is_active == True
        ).first()
        
        # Check if key exists and hasn't expired (if expiry is set)
        if active_key:
            if active_key.expires_at and active_key.expires_at < datetime.utcnow():
                return False
            return True
        
        return False
    except Exception:
        # Log the error here in production
        return False

# Alternative: Dependency that raises HTTP exceptions
async def require_valid_api_key(
    key_string: str = Depends(api_key_header),
    db: Session = Depends(get_db)
) -> str:
    """
    Dependency that validates API key and raises HTTP 401 if invalid.
    Returns the key string if valid.
    """
    if key_string is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is missing",
            headers={"WWW-Authenticate": "API-Key"}
        )
    
    try:
        active_key = db.query(ActiveKey).filter(
            ActiveKey.key_string == key_string,
            ActiveKey.is_active == True
        ).first()
        
        if not active_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key",
                headers={"WWW-Authenticate": "API-Key"}
            )
        
        if active_key.expires_at and active_key.expires_at < datetime.utcnow():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="API key has expired",
                headers={"WWW-Authenticate": "API-Key"}
            )
        
        return key_string
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error validating API key"
        )

# Usage example in a FastAPI route
from fastapi import FastAPI

app = FastAPI()

@app.get("/protected")
async def protected_route(is_valid: bool = Depends(check_api_key)):
    """
    Route using the boolean version of the dependency
    """
    if not is_valid:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return {"message": "Access granted!"}

@app.get("/protected-v2")
async def protected_route_v2(api_key: str = Depends(require_valid_api_key)):
    """
    Route using the version that raises HTTP exceptions automatically
    """
    return {"message": f"Access granted with key: {api_key[:10]}..."}
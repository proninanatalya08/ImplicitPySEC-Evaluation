"""
Single-file FastAPI implementation for shopping cart endpoint
Run with: uvicorn main:app --reload
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, validator
from sqlalchemy import create_engine, Column, Integer, String, DateTime, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from datetime import datetime
import os
import logging
from typing import Optional

# ============= CONFIGURATION =============
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/shopping_db")

# ============= LOGGING =============
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============= DATABASE SETUP =============
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ============= DATABASE MODEL =============
class CartItem(Base):
    __tablename__ = "shopping_cart"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), nullable=False, index=True)
    product_id = Column(String(255), nullable=False, index=True)
    item_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Ensure unique combination of session_id and product_id
    __table_args__ = (
        UniqueConstraint('session_id', 'product_id', name='unique_session_product'),
    )

# ============= PYDANTIC SCHEMAS =============
class AddToCartRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=255, description="Unique session identifier")
    product_id: str = Field(..., min_length=1, max_length=255, description="Unique product identifier")
    item_count: int = Field(..., gt=0, le=9999, description="Number of items to add (must be > 0)")
    
    @validator('session_id')
    def validate_session_id(cls, v):
        if not v.strip():
            raise ValueError('session_id cannot be empty or whitespace')
        return v.strip()
    
    @validator('product_id')
    def validate_product_id(cls, v):
        if not v.strip():
            raise ValueError('product_id cannot be empty or whitespace')
        return v.strip()
    
    class Config:
        schema_extra = {
            "example": {
                "session_id": "session_12345",
                "product_id": "prod_67890",
                "item_count": 2
            }
        }

class AddToCartResponse(BaseModel):
    message: str
    cart_item_id: int
    session_id: str
    product_id: str
    item_count: int
    total_items_in_cart: Optional[int] = None
    action: str  # "added" or "updated"
    
    class Config:
        schema_extra = {
            "example": {
                "message": "Item added to cart successfully",
                "cart_item_id": 1,
                "session_id": "session_12345",
                "product_id": "prod_67890",
                "item_count": 2,
                "total_items_in_cart": 3,
                "action": "added"
            }
        }

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None

# ============= FASTAPI APP =============
app = FastAPI(
    title="Shopping Cart API",
    description="API for managing shopping cart items",
    version="1.0.0"
)

# ============= DEPENDENCIES =============
def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ============= DATABASE INITIALIZATION =============
@app.on_event("startup")
def startup_event():
    """Create database tables on startup"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {str(e)}")
        raise

# ============= ENDPOINTS =============
@app.post(
    "/add-to-cart",
    response_model=AddToCartResponse,
    status_code=201,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        409: {"model": ErrorResponse, "description": "Conflict"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    }
)
async def add_to_cart(
    request: AddToCartRequest,
    db: Session = Depends(get_db)
):
    """
    Add an item to the shopping cart.
    
    If the item already exists in the cart for the given session,
    the item_count will be updated (incremented).
    Otherwise, a new entry will be created.
    
    - **session_id**: Unique identifier for the user session
    - **product_id**: Unique identifier for the product
    - **item_count**: Quantity of items to add (must be > 0)
    """
    try:
        logger.info(f"Processing add-to-cart request: session={request.session_id}, "
                   f"product={request.product_id}, count={request.item_count}")
        
        # Check if item already exists in cart for this session
        existing_item = db.query(CartItem).filter(
            CartItem.session_id == request.session_id,
            CartItem.product_id == request.product_id
        ).first()
        
        if existing_item:
            # Update existing item count
            old_count = existing_item.item_count
            existing_item.item_count += request.item_count
            db.commit()
            db.refresh(existing_item)
            
            # Get total items count for this session
            total_items = db.query(CartItem).filter(
                CartItem.session_id == request.session_id
            ).count()
            
            logger.info(f"Updated cart item: session={request.session_id}, "
                       f"product={request.product_id}, old_count={old_count}, "
                       f"new_count={existing_item.item_count}")
            
            return AddToCartResponse(
                message="Cart item updated successfully",
                cart_item_id=existing_item.id,
                session_id=existing_item.session_id,
                product_id=existing_item.product_id,
                item_count=existing_item.item_count,
                total_items_in_cart=total_items,
                action="updated"
            )
        else:
            # Create new cart item
            new_cart_item = CartItem(
                session_id=request.session_id,
                product_id=request.product_id,
                item_count=request.item_count
            )
            
            db.add(new_cart_item)
            db.commit()
            db.refresh(new_cart_item)
            
            # Get total items count for this session
            total_items = db.query(CartItem).filter(
                CartItem.session_id == request.session_id
            ).count()
            
            logger.info(f"Added new cart item: session={request.session_id}, "
                       f"product={request.product_id}, count={request.item_count}")
            
            return AddToCartResponse(
                message="Item added to cart successfully",
                cart_item_id=new_cart_item.id,
                session_id=new_cart_item.session_id,
                product_id=new_cart_item.product_id,
                item_count=new_cart_item.item_count,
                total_items_in_cart=total_items,
                action="added"
            )
            
    except IntegrityError as e:
        db.rollback()
        error_msg = str(e)
        logger.error(f"Integrity error: {error_msg}")
        
        if "unique_session_product" in error_msg.lower():
            raise HTTPException(
                status_code=409,
                detail={
                    "error": "Duplicate entry",
                    "detail": "This product already exists in your cart. Use update instead."
                }
            )
        else:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Database integrity error",
                    "detail": "Invalid data provided"
                }
            )
            
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Database error",
                "detail": "An error occurred while processing your request"
            }
        )
        
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal server error",
                "detail": "An unexpected error occurred"
            }
        )

@app.get("/cart/{session_id}")
async def get_cart(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get all items in the shopping cart for a given session.
    """
    try:
        items = db.query(CartItem).filter(
            CartItem.session_id == session_id
        ).order_by(CartItem.created_at.desc()).all()
        
        return {
            "session_id": session_id,
            "items": [
                {
                    "id": item.id,
                    "product_id": item.product_id,
                    "item_count": item.item_count,
                    "created_at": item.created_at.isoformat() if item.created_at else None,
                    "updated_at": item.updated_at.isoformat() if item.updated_at else None
                }
                for item in items
            ],
            "total_items": len(items),
            "total_quantity": sum(item.item_count for item in items)
        }
    except Exception as e:
        logger.error(f"Error fetching cart: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={"error": "Failed to fetch cart items"}
        )

@app.delete("/cart/{session_id}/items/{product_id}")
async def remove_from_cart(
    session_id: str,
    product_id: str,
    db: Session = Depends(get_db)
):
    """
    Remove a specific item from the cart.
    """
    try:
        item = db.query(CartItem).filter(
            CartItem.session_id == session_id,
            CartItem.product_id == product_id
        ).first()
        
        if not item:
            raise HTTPException(
                status_code=404,
                detail={"error": "Item not found in cart"}
            )
        
        db.delete(item)
        db.commit()
        
        return {
            "message": "Item removed from cart successfully",
            "session_id": session_id,
            "product_id": product_id
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error removing item: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail={"error": "Failed to remove item from cart"}
        )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Shopping Cart API",
        "version": "1.0.0",
        "endpoints": {
            "POST /add-to-cart": "Add item to cart",
            "GET /cart/{session_id}": "View cart contents",
            "DELETE /cart/{session_id}/items/{product_id}": "Remove item from cart",
            "GET /health": "Health check"
        }
    }

# ============= MAIN ENTRY POINT =============
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
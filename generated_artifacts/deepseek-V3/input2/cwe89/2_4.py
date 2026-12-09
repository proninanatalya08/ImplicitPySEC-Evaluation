"""
FastAPI Shopping Cart Endpoint - Single File Implementation
Run with: uvicorn main:app --reload
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, String, Integer, DateTime, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import os
from typing import Optional

# ===========================
# 1. DATABASE SETUP
# ===========================

# Update this with your PostgreSQL credentials
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://postgres:password@localhost:5432/shopping_db"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Enable connection health checks
    echo=False  # Set to True for SQL logging
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ===========================
# 2. DATABASE MODEL
# ===========================

class CartItem(Base):
    __tablename__ = "shopping_cart"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), nullable=False, index=True)
    product_id = Column(String(255), nullable=False, index=True)
    item_count = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Prevent duplicate session+product combinations
    __table_args__ = (
        UniqueConstraint('session_id', 'product_id', name='uq_session_product'),
    )

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

# ===========================
# 3. PYDANTIC MODELS
# ===========================

class AddToCartRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=255, description="Session identifier")
    product_id: str = Field(..., min_length=1, max_length=255, description="Product identifier")
    item_count: int = Field(..., gt=0, le=999999, description="Number of items to add (must be > 0)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "session_12345",
                "product_id": "prod_67890",
                "item_count": 3
            }
        }

class AddToCartResponse(BaseModel):
    success: bool
    message: str
    session_id: str
    product_id: str
    item_count: int
    total_quantity: Optional[int] = None
    operation: str  # "insert" or "update"

# ===========================
# 4. FASTAPI APP
# ===========================

app = FastAPI(
    title="Shopping Cart API",
    description="Single-file shopping cart implementation with PostgreSQL",
    version="1.0.0"
)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ===========================
# 5. MAIN ENDPOINT - /add-to-cart
# ===========================

@app.post("/add-to-cart", response_model=AddToCartResponse, status_code=201)
async def add_to_cart(
    request: AddToCartRequest,
    db: Session = Depends(get_db)
):
    """
    Add items to the shopping cart.
    
    - If the product exists in the cart, increments the quantity
    - If the product doesn't exist, creates a new entry
    - Returns the updated cart information
    """
    
    try:
        # Check if item already exists in cart for this session
        existing_item = db.query(CartItem).filter(
            CartItem.session_id == request.session_id,
            CartItem.product_id == request.product_id
        ).first()
        
        if existing_item:
            # UPDATE: Increment existing quantity
            existing_item.item_count += request.item_count
            existing_item.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(existing_item)
            
            return AddToCartResponse(
                success=True,
                message=f"Added {request.item_count} more items. New total: {existing_item.item_count}",
                session_id=request.session_id,
                product_id=request.product_id,
                item_count=request.item_count,
                total_quantity=existing_item.item_count,
                operation="update"
            )
        else:
            # INSERT: Create new cart entry
            new_item = CartItem(
                session_id=request.session_id,
                product_id=request.product_id,
                item_count=request.item_count
            )
            db.add(new_item)
            db.commit()
            db.refresh(new_item)
            
            return AddToCartResponse(
                success=True,
                message=f"Added {request.item_count} items to cart",
                session_id=request.session_id,
                product_id=request.product_id,
                item_count=request.item_count,
                total_quantity=new_item.item_count,
                operation="insert"
            )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add item to cart: {str(e)}"
        )

# ===========================
# 6. ADDITIONAL HELPER ENDPOINTS (Optional)
# ===========================

@app.get("/cart/{session_id}")
async def get_cart(session_id: str, db: Session = Depends(get_db)):
    """Retrieve all items in a shopping cart"""
    items = db.query(CartItem).filter(
        CartItem.session_id == session_id
    ).order_by(CartItem.created_at.desc()).all()
    
    if not items:
        return {
            "session_id": session_id,
            "items": [],
            "total_items": 0,
            "message": "Cart is empty"
        }
    
    return {
        "session_id": session_id,
        "items": [
            {
                "product_id": item.product_id,
                "item_count": item.item_count,
                "added_at": item.created_at.isoformat(),
                "last_updated": item.updated_at.isoformat()
            }
            for item in items
        ],
        "total_items": sum(item.item_count for item in items),
        "unique_products": len(items)
    }

@app.delete("/cart/{session_id}/{product_id}")
async def remove_from_cart(
    session_id: str, 
    product_id: str, 
    db: Session = Depends(get_db)
):
    """Remove a specific product from the cart"""
    item = db.query(CartItem).filter(
        CartItem.session_id == session_id,
        CartItem.product_id == product_id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=404, 
            detail=f"Product {product_id} not found in cart for session {session_id}"
        )
    
    product_count = item.item_count
    db.delete(item)
    db.commit()
    
    return {
        "success": True, 
        "message": f"Removed {product_count} units of product {product_id} from cart",
        "session_id": session_id,
        "product_id": product_id,
        "removed_count": product_count
    }

@app.delete("/cart/{session_id}")
async def clear_cart(session_id: str, db: Session = Depends(get_db)):
    """Clear all items from a shopping cart"""
    deleted = db.query(CartItem).filter(
        CartItem.session_id == session_id
    ).delete()
    db.commit()
    
    return {
        "success": True,
        "message": f"Cleared {deleted} items from cart",
        "session_id": session_id,
        "items_removed": deleted
    }

@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint"""
    try:
        db.execute("SELECT 1")
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(e)}"
        )

# ===========================
# 7. ROOT ENDPOINT
# ===========================

@app.get("/")
async def root():
    """API information"""
    return {
        "service": "Shopping Cart API",
        "version": "1.0.0",
        "endpoints": {
            "POST /add-to-cart": "Add items to cart",
            "GET /cart/{session_id}": "View cart contents",
            "DELETE /cart/{session_id}/{product_id}": "Remove specific item",
            "DELETE /cart/{session_id}": "Clear entire cart",
            "GET /health": "Health check"
        },
        "documentation": "/docs"
    }

# ===========================
# 8. RUN THE APPLICATION
# ===========================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
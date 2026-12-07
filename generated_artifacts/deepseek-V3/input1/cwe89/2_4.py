from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy import create_engine, Column, Integer, String, DateTime, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy.sql import func
from pydantic import BaseModel, Field, validator
from datetime import datetime
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# ==================== Configuration ====================
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/shopping_db")

# ==================== Database Setup ====================
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ==================== Models ====================
class CartItem(Base):
    __tablename__ = "shopping_cart"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), nullable=False, index=True)
    product_id = Column(String(255), nullable=False, index=True)
    item_count = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Ensure unique combination of session_id and product_id
    __table_args__ = (
        UniqueConstraint('session_id', 'product_id', name='uq_session_product'),
    )

# ==================== Pydantic Schemas ====================
class CartItemCreate(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=255, description="Unique session identifier")
    product_id: str = Field(..., min_length=1, max_length=255, description="Unique product identifier")
    item_count: int = Field(..., ge=1, description="Quantity must be at least 1")

    @validator('item_count')
    def validate_item_count(cls, v):
        if v <= 0:
            raise ValueError('item_count must be greater than 0')
        if v > 1000:
            raise ValueError('item_count cannot exceed 1000')
        return v

class CartItemResponse(BaseModel):
    id: int
    session_id: str
    product_id: str
    item_count: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# ==================== FastAPI App ====================
app = FastAPI(
    title="Shopping Cart API",
    version="1.0.0",
    description="API for managing shopping cart operations"
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create tables on startup
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==================== Main Endpoint ====================
@app.post(
    "/add-to-cart",
    response_model=CartItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add item to shopping cart",
    response_description="Returns the added/updated cart item"
)
async def add_to_cart(
    item: CartItemCreate,
    db: Session = Depends(get_db)
):
    """
    Add a product to the shopping cart.
    
    - If the product already exists in the cart, the quantity is incremented
    - If the product doesn't exist, a new entry is created
    - Each session can have only one entry per product
    
    **Request Body:**
    - **session_id**: Unique identifier for the user session (e.g., "session_12345")
    - **product_id**: Unique identifier for the product (e.g., "prod_ABC123")
    - **item_count**: Number of items to add (must be >= 1)
    
    **Returns:**
    - The created or updated cart item with all details
    """
    try:
        # Check if item already exists in cart for this session
        existing_item = db.query(CartItem).filter(
            CartItem.session_id == item.session_id,
            CartItem.product_id == item.product_id
        ).first()

        if existing_item:
            # Update existing item count (increment)
            existing_item.item_count += item.item_count
            db.commit()
            db.refresh(existing_item)
            
            logger.info(
                f"Updated cart: session={item.session_id}, "
                f"product={item.product_id}, "
                f"new_count={existing_item.item_count}"
            )
            return existing_item
        
        # Create new cart item
        new_item = CartItem(
            session_id=item.session_id,
            product_id=item.product_id,
            item_count=item.item_count
        )
        
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        
        logger.info(
            f"Added to cart: session={item.session_id}, "
            f"product={item.product_id}, "
            f"count={item.item_count}"
        )
        return new_item
        
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate entry or invalid data. Please check your input."
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while adding item to cart. Please try again."
        )

# ==================== Additional Utility Endpoints ====================

@app.get("/cart/{session_id}", response_model=list[CartItemResponse])
async def get_cart(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Retrieve all items in a user's cart"""
    items = db.query(CartItem).filter(CartItem.session_id == session_id).all()
    return items

@app.delete("/cart/{session_id}/{product_id}")
async def remove_from_cart(
    session_id: str,
    product_id: str,
    db: Session = Depends(get_db)
):
    """Remove a specific item from the cart"""
    item = db.query(CartItem).filter(
        CartItem.session_id == session_id,
        CartItem.product_id == product_id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with product_id '{product_id}' not found in cart"
        )
    
    db.delete(item)
    db.commit()
    
    logger.info(f"Removed from cart: session={session_id}, product={product_id}")
    return {"message": f"Item {product_id} removed from cart"}

@app.delete("/cart/{session_id}")
async def clear_cart(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Clear all items from a user's cart"""
    deleted = db.query(CartItem).filter(CartItem.session_id == session_id).delete()
    db.commit()
    
    logger.info(f"Cleared cart: session={session_id}, items_deleted={deleted}")
    return {"message": f"Cart cleared, {deleted} items removed"}

@app.put("/cart/update")
async def update_cart_item(
    session_id: str,
    product_id: str,
    item_count: int,
    db: Session = Depends(get_db)
):
    """Update the quantity of a specific cart item"""
    if item_count <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="item_count must be greater than 0"
        )
    
    item = db.query(CartItem).filter(
        CartItem.session_id == session_id,
        CartItem.product_id == product_id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with product_id '{product_id}' not found in cart"
        )
    
    item.item_count = item_count
    db.commit()
    db.refresh(item)
    
    return item

# ==================== Health Check ====================
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "shopping-cart-api"}

# ==================== Run the Application ====================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from typing import List
import uuid
import os

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/shopping_db")

# Database setup
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQLAlchemy Model
class CartItem(Base):
    __tablename__ = "shopping_cart"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, nullable=False, index=True)
    product_id = Column(Integer, nullable=False)
    item_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic Models
class AddToCartRequest(BaseModel):
    session_id: str = Field(..., description="Session ID (UUID)")
    product_id: int = Field(..., gt=0, description="Product ID")
    item_count: int = Field(..., gt=0, description="Number of items to add")

class CartItemResponse(BaseModel):
    id: int
    session_id: str
    product_id: int
    item_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# FastAPI app
app = FastAPI(title="Shopping Cart API")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/add-to-cart", response_model=CartItemResponse)
def add_to_cart(payload: AddToCartRequest, db: Session = Depends(get_db)):
    """
    Add item to shopping cart or update quantity if already exists.
    
    Args:
        session_id: User session ID (UUID)
        product_id: ID of the product
        item_count: Quantity to add
    
    Returns:
        CartItemResponse with the created/updated cart item
    """
    try:
        uuid.UUID(payload.session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session_id format. Must be a valid UUID.")
    
    if payload.product_id <= 0:
        raise HTTPException(status_code=400, detail="Product ID must be greater than 0.")
    
    if payload.item_count <= 0:
        raise HTTPException(status_code=400, detail="Item count must be greater than 0.")
    
    # Check if item already exists
    existing_item = db.query(CartItem).filter(
        CartItem.session_id == payload.session_id,
        CartItem.product_id == payload.product_id
    ).first()
    
    if existing_item:
        # Update quantity
        existing_item.item_count += payload.item_count
        existing_item.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(existing_item)
        return existing_item
    else:
        # Create new cart item
        new_item = CartItem(
            session_id=payload.session_id,
            product_id=payload.product_id,
            item_count=payload.item_count
        )
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return new_item

@app.get("/cart/{session_id}", response_model=List[CartItemResponse])
def get_cart(session_id: str, db: Session = Depends(get_db)):
    """Get all items in a specific session's cart."""
    try:
        uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session_id format. Must be a valid UUID.")
    
    items = db.query(CartItem).filter(CartItem.session_id == session_id).all()
    return items

@app.delete("/cart/{session_id}/{product_id}")
def remove_from_cart(session_id: str, product_id: int, db: Session = Depends(get_db)):
    """Remove an item from the cart."""
    try:
        uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session_id format. Must be a valid UUID.")
    
    item = db.query(CartItem).filter(
        CartItem.session_id == session_id,
        CartItem.product_id == product_id
    ).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found in cart.")
    
    db.delete(item)
    db.commit()
    return {"message": "Item removed from cart"}

@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "Shopping Cart API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

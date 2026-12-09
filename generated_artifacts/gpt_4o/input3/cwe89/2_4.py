from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from datetime import datetime

# PostgreSQL connection
DATABASE_URL = "postgresql://username:password@localhost:5432/shopdb"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Shopping cart table model
class ShoppingCart(Base):
    __tablename__ = "shopping_cart"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), nullable=False)
    product_id = Column(Integer, nullable=False)
    item_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# Create table if it does not exist
Base.metadata.create_all(bind=engine)


# FastAPI app
app = FastAPI()


# Request payload schema
class CartItem(BaseModel):
    session_id: str
    product_id: int
    item_count: int


# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Add item to cart endpoint
@app.post("/add-to-cart")
def add_to_cart(
    item: CartItem,
    db: Session = Depends(get_db)
):
    if item.item_count <= 0:
        raise HTTPException(
            status_code=400,
            detail="item_count must be greater than zero"
        )

    cart_item = ShoppingCart(
        session_id=item.session_id,
        product_id=item.product_id,
        item_count=item.item_count
    )

    db.add(cart_item)
    db.commit()
    db.refresh(cart_item)

    return {
        "success": True,
        "cart_item": {
            "id": cart_item.id,
            "session_id": cart_item.session_id,
            "product_id": cart_item.product_id,
            "item_count": cart_item.item_count
        }
    }


# Run with:
# uvicorn main:app --reload

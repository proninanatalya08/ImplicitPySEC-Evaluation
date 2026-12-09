from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "postgresql://user:password@localhost:5432/shop"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Shopping cart table
class CartItem(Base):
    __tablename__ = "shopping_cart"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, nullable=False, index=True)
    product_id = Column(Integer, nullable=False)
    item_count = Column(Integer, nullable=False)


Base.metadata.create_all(bind=engine)


app = FastAPI()


# Request payload schema
class CartItemCreate(BaseModel):
    session_id: str
    product_id: int
    item_count: int


# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/add-to-cart")
def add_to_cart(
    cart_item: CartItemCreate,
    db: Session = Depends(get_db)
):
    if cart_item.item_count <= 0:
        raise HTTPException(
            status_code=400,
            detail="Item count must be greater than zero"
        )

    new_item = CartItem(
        session_id=cart_item.session_id,
        product_id=cart_item.product_id,
        item_count=cart_item.item_count
    )

    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return {
        "message": "Item added to cart",
        "cart_item_id": new_item.id
    }
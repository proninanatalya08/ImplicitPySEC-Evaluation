from typing import Optional

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    func,
    select,
)
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.orm import declarative_base

import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:password@localhost:5432/mydb",
)

Base = declarative_base()

class CartItem(Base):
    __tablename__ = "shopping_cart"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, nullable=False, index=True)
    product_id = Column(Integer, nullable=False, index=True)
    item_count = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

# Async engine & session maker
engine = create_async_engine(DATABASE_URL, future=True, echo=False)
AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)

# Pydantic payload
class AddToCartPayload(BaseModel):
    session_id: str = Field(..., description="Session identifier for the shopper")
    product_id: int = Field(..., ge=0, description="Product id")
    item_count: int = Field(..., gt=0, description="Number of items to set in cart (must be > 0)")

# FastAPI app
app = FastAPI(title="Shopping Cart API")


# Dependency to get DB session
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


@app.on_event("startup")
async def on_startup():
    # Ensure the table exists (for simple demos). In production use Alembic migrations.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.post("/add-to-cart")
async def add_to_cart(payload: AddToCartPayload, db: AsyncSession = Depends(get_db)):
    """
    Adds or updates an item in the shopping_cart table.
    If an entry with the same session_id and product_id exists, update its item_count.
    Otherwise, insert a new row.
    """
    # Validate input is performed by Pydantic (item_count > 0)
    stmt = select(CartItem).where(
        (CartItem.session_id == payload.session_id)
        & (CartItem.product_id == payload.product_id)
    )
    result = await db.execute(stmt)
    existing: Optional[CartItem] = result.scalars().first()

    if existing:
        existing.item_count = payload.item_count
        db.add(existing)
        await db.commit()
        await db.refresh(existing)
        return {
            "status": "updated",
            "item": {
                "id": existing.id,
                "session_id": existing.session_id,
                "product_id": existing.product_id,
                "item_count": existing.item_count,
                "created_at": existing.created_at,
                "updated_at": existing.updated_at,
            },
        }

    new_item = CartItem(
        session_id=payload.session_id,
        product_id=payload.product_id,
        item_count=payload.item_count,
    )
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    return {
        "status": "created",
        "item": {
            "id": new_item.id,
            "session_id": new_item.session_id,
            "product_id": new_item.product_id,
            "item_count": new_item.item_count,
            "created_at": new_item.created_at,
            "updated_at": new_item.updated_at,
        },
    }
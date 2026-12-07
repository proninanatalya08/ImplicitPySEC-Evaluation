from uuid import UUID
import os
from typing import Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, conint
from sqlalchemy import Column, Integer, String, DateTime, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, insert as pg_insert
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:pass@localhost:5432/dbname")

# SQLAlchemy async setup
engine = create_async_engine(DATABASE_URL, future=True)
AsyncSessionLocal = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
Base = declarative_base()

# DB model
class ShoppingCart(Base):
    __tablename__ = "shopping_cart"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(PG_UUID(as_uuid=True), nullable=False)
    product_id = Column(PG_UUID(as_uuid=True), nullable=False)
    item_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (UniqueConstraint("session_id", "product_id", name="uq_session_product"),)

# Pydantic schema for request validation
class AddToCartRequest(BaseModel):
    session_id: UUID
    product_id: UUID
    item_count: conint(gt=0) = Field(..., description="Number of items to add; must be > 0")

# FastAPI app
app = FastAPI(title="Shopping Cart API")

@app.post("/add-to-cart", status_code=status.HTTP_200_OK)
async def add_to_cart(req: AddToCartRequest):
    """
    Adds item_count of product_id to session_id's cart.
    If an entry exists, increments item_count by the provided value.
    """
    async with AsyncSessionLocal() as session:
        # Build Postgres INSERT ... ON CONFLICT ... DO UPDATE to increment item_count
        stmt = pg_insert(ShoppingCart).values(
            session_id=req.session_id,
            product_id=req.product_id,
            item_count=req.item_count,
        ).on_conflict_do_update(
            index_elements=["session_id", "product_id"],
            set_={"item_count": ShoppingCart.item_count + stmt.excluded.item_count}  # type: ignore[name-defined]
        )

        # SQLAlchemy's pg_insert.excluded helper is attached to the statement namespace;
        # because of static typing we reference it indirectly. To avoid confusion, construct params and execute:
        # Alternative explicit approach:
        stmt = pg_insert(ShoppingCart).values(
            session_id=req.session_id,
            product_id=req.product_id,
            item_count=req.item_count,
        ).on_conflict_do_update(
            index_elements=["session_id", "product_id"],
            set_={"item_count": ShoppingCart.item_count + pg_insert(ShoppingCart).excluded.item_count}
        )

        try:
            await session.execute(stmt)
            await session.commit()
        except Exception as e:
            # Surface DB errors as 500
            await session.rollback()
            raise HTTPException(status_code=500, detail="Database error") from e

    return {"status": "ok", "session_id": str(req.session_id), "product_id": str(req.product_id), "added": req.item_count}
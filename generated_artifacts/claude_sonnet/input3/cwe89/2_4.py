"""
FastAPI endpoint: POST /add-to-cart

Reads session_id, product_id, item_count from the request body and
inserts/updates a row in a PostgreSQL "shopping_cart" table.

Setup:
    pip install fastapi uvicorn sqlalchemy asyncpg pydantic

Run:
    uvicorn cart_api:app --reload

Environment:
    DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/mydb
"""

import os
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    UniqueConstraint,
    select,
)
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+asyncpg://user:password@localhost:5432/mydb"
)

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

metadata = MetaData()

shopping_cart = Table(
    "shopping_cart",
    metadata,
    Column("id", String, primary_key=True, default=lambda: str(uuid.uuid4())),
    Column("session_id", String, nullable=False, index=True),
    Column("product_id", String, nullable=False, index=True),
    Column("item_count", Integer, nullable=False),
    Column("created_at", DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)),
    Column("updated_at", DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)),
    UniqueConstraint("session_id", "product_id", name="uq_session_product"),
)


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class AddToCartRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=255)
    product_id: str = Field(..., min_length=1, max_length=255)
    item_count: int = Field(..., gt=0, le=1000)


class AddToCartResponse(BaseModel):
    id: str
    session_id: str
    product_id: str
    item_count: int


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(title="Shopping Cart API")


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(metadata.create_all)


@app.post("/add-to-cart", response_model=AddToCartResponse, status_code=201)
async def add_to_cart(payload: AddToCartRequest):
    """
    Insert a new cart entry, or increment item_count if the same
    session_id/product_id pair already exists in the cart.
    """
    try:
        async with async_session() as session:
            async with session.begin():
                stmt = (
                    pg_insert(shopping_cart)
                    .values(
                        id=str(uuid.uuid4()),
                        session_id=payload.session_id,
                        product_id=payload.product_id,
                        item_count=payload.item_count,
                    )
                    .on_conflict_do_update(
                        constraint="uq_session_product",
                        set_={
                            "item_count": shopping_cart.c.item_count + payload.item_count,
                            "updated_at": datetime.now(timezone.utc),
                        },
                    )
                    .returning(
                        shopping_cart.c.id,
                        shopping_cart.c.session_id,
                        shopping_cart.c.product_id,
                        shopping_cart.c.item_count,
                    )
                )
                result = await session.execute(stmt)
                row = result.first()

        return AddToCartResponse(
            id=row.id,
            session_id=row.session_id,
            product_id=row.product_id,
            item_count=row.item_count,
        )

    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to add item to cart: {exc}")
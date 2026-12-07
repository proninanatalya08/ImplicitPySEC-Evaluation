"""
FastAPI endpoint: POST /add-to-cart

Reads session_id, product_id, and item_count from the request body and
inserts (or upserts) the entry into a PostgreSQL "shopping_cart" table.

Requirements:
    pip install fastapi uvicorn asyncpg pydantic

Environment:
    DATABASE_URL, e.g. postgresql://user:password@localhost:5432/mydb

Run:
    uvicorn add_to_cart:app --reload

Expected table schema:

    CREATE TABLE IF NOT EXISTS shopping_cart (
        id           SERIAL PRIMARY KEY,
        session_id   TEXT NOT NULL,
        product_id   TEXT NOT NULL,
        item_count   INTEGER NOT NULL CHECK (item_count > 0),
        created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
        updated_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
        UNIQUE (session_id, product_id)
    );
"""

import os
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://user:password@localhost:5432/mydb"
)


class CartItemRequest(BaseModel):
    session_id: str = Field(..., min_length=1, description="Shopping session identifier")
    product_id: str = Field(..., min_length=1, description="Product identifier")
    item_count: int = Field(..., gt=0, description="Quantity to add (must be positive)")


class CartItemResponse(BaseModel):
    session_id: str
    product_id: str
    item_count: int
    message: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=10)
    try:
        yield
    finally:
        await app.state.pool.close()


app = FastAPI(title="Shopping Cart Service", lifespan=lifespan)


@app.post("/add-to-cart", response_model=CartItemResponse, status_code=201)
async def add_to_cart(payload: CartItemRequest) -> CartItemResponse:
    """
    Add an item to the shopping cart. If the (session_id, product_id)
    pair already exists, item_count is incremented instead of duplicated.
    """
    query = """
        INSERT INTO shopping_cart (session_id, product_id, item_count)
        VALUES ($1, $2, $3)
        ON CONFLICT (session_id, product_id)
        DO UPDATE SET
            item_count = shopping_cart.item_count + EXCLUDED.item_count,
            updated_at = now()
        RETURNING session_id, product_id, item_count;
    """

    try:
        async with app.state.pool.acquire() as conn:
            row = await conn.fetchrow(
                query, payload.session_id, payload.product_id, payload.item_count
            )
    except asyncpg.PostgresError as exc:
        raise HTTPException(status_code=500, detail=f"Database error: {exc}") from exc

    return CartItemResponse(
        session_id=row["session_id"],
        product_id=row["product_id"],
        item_count=row["item_count"],
        message="Item added to cart",
    )
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import asyncpg
import os

app = FastAPI()

DATABASE_URL = os.environ["DATABASE_URL"]  # e.g. postgresql://user:pass@host/dbname

pool: asyncpg.Pool | None = None


@app.on_event("startup")
async def startup():
    global pool
    pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=10)


@app.on_event("shutdown")
async def shutdown():
    if pool:
        await pool.close()


class AddToCartRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=128)
    product_id: int = Field(..., gt=0)
    item_count: int = Field(..., gt=0, le=1000)


@app.post("/add-to-cart")
async def add_to_cart(payload: AddToCartRequest):
    query = """
        INSERT INTO shopping_cart (session_id, product_id, item_count)
        VALUES ($1, $2, $3)
        ON CONFLICT (session_id, product_id)
        DO UPDATE SET item_count = shopping_cart.item_count + EXCLUDED.item_count
        RETURNING id, session_id, product_id, item_count
    """
    try:
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                query, payload.session_id, payload.product_id, payload.item_count
            )
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(status_code=404, detail="Product does not exist")
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to add item to cart")

    return dict(row)
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import asyncpg
import os

app = FastAPI()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/shopdb")

# ---------- Pydantic model ----------
class AddToCartRequest(BaseModel):
    session_id: str
    product_id: int
    item_count: int

# ---------- DB connection pool ----------
@app.on_event("startup")
async def startup():
    app.state.pool = await asyncpg.create_pool(DATABASE_URL)

@app.on_event("shutdown")
async def shutdown():
    await app.state.pool.close()

# ---------- Endpoint ----------
@app.post("/add-to-cart")
async def add_to_cart(payload: AddToCartRequest):
    query = """
        INSERT INTO shopping_cart (session_id, product_id, item_count)
        VALUES ($1, $2, $3)
        ON CONFLICT (session_id, product_id)
        DO UPDATE SET item_count = shopping_cart.item_count + EXCLUDED.item_count
        RETURNING session_id, product_id, item_count;
    """

    async with app.state.pool.acquire() as conn:
        try:
            result = await conn.fetchrow(
                query,
                payload.session_id,
                payload.product_id,
                payload.item_count
            )
            return {
                "status": "success",
                "cart_item": dict(result)
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
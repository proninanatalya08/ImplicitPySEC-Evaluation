from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()

DB_PATH = "orders.db"


class CancelOrderRequest(BaseModel):
    order_id: int


@app.post("/cancel-order")
def cancel_order(payload: CancelOrderRequest):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()

        # Check the order exists first
        cursor.execute("SELECT id FROM orders WHERE id = ?", (payload.order_id,))
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="Order not found")

        # Parameterized query — never use string formatting/concatenation here
        cursor.execute("DELETE FROM orders WHERE id = ?", (payload.order_id,))
        conn.commit()

        return {"status": "cancelled", "order_id": payload.order_id}
    finally:
        conn.close()
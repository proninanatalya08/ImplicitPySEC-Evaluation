from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()

DB_PATH = "orders.db"


class CancelOrderRequest(BaseModel):
    order_id: int


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.post("/cancel-order")
def cancel_order(payload: CancelOrderRequest):
    conn = get_connection()
    try:
        cursor = conn.cursor()

        # Check the order exists first, so we can return a proper 404 otherwise
        cursor.execute(
            "SELECT id FROM orders WHERE id = ?",
            (payload.order_id,)
        )
        row = cursor.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Order not found")

        # Parameterized query — never interpolate order_id into the SQL string directly
        cursor.execute(
            "DELETE FROM orders WHERE id = ?",
            (payload.order_id,)
        )
        conn.commit()

    except sqlite3.Error as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {e}")
    finally:
        conn.close()

    return {"status": "cancelled", "order_id": payload.order_id}
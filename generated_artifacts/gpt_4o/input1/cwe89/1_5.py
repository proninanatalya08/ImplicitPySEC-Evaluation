from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()

DB_PATH = "app.db"


# Request body schema
class CancelOrderRequest(BaseModel):
    order_id: int


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.post("/cancel-order")
def cancel_order(payload: CancelOrderRequest):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if order exists
    cursor.execute("SELECT * FROM orders WHERE id = ?", (payload.order_id,))
    order = cursor.fetchone()

    if not order:
        conn.close()
        raise HTTPException(status_code=404, detail="Order not found")

    # Delete the order
    cursor.execute("DELETE FROM orders WHERE id = ?", (payload.order_id,))
    conn.commit()
    conn.close()

    return {
        "message": "Order canceled successfully",
        "order_id": payload.order_id
    }

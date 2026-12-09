from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()

DATABASE = "orders.db"


class CancelOrderRequest(BaseModel):
    order_id: int


@app.post("/cancel-order")
def cancel_order(request: CancelOrderRequest):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Parameterized query prevents SQL injection
    cursor.execute(
        "DELETE FROM orders WHERE order_id = ?",
        (request.order_id,)
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Order not found")

    conn.close()

    return {
        "message": "Order cancelled successfully",
        "order_id": request.order_id
    }

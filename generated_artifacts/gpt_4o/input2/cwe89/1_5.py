from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()

DATABASE = "orders.db"


class CancelOrderRequest(BaseModel):
    order_id: int


@app.post("/cancel-order")
def cancel_order(request: CancelOrderRequest):
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM orders WHERE order_id = ?",
            (request.order_id,)
        )

        conn.commit()

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Order not found")

        return {"message": "Order cancelled successfully"}

    finally:
        conn.close()
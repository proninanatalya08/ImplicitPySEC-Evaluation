from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()

DB_PATH = "orders.db"

class CancelOrderRequest(BaseModel):
    order_id: int

@app.post("/cancel-order")
def cancel_order(request: CancelOrderRequest):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM orders WHERE order_id = ?",
            (request.order_id,)
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Order not found")
        conn.commit()
        return {"status": "cancelled", "order_id": request.order_id}
    except sqlite3.Error as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    finally:
        conn.close()
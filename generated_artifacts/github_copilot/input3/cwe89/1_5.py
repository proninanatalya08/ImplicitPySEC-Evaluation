from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()
DB_PATH = "orders.db"  # local SQLite file


class CancelOrderRequest(BaseModel):
    order_id: str  # allow numeric or string ids; convert if you prefer int


def get_conn():
    # simple per-request connection (sufficient for local/small apps)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.post("/cancel-order")
def cancel_order(payload: CancelOrderRequest):
    conn = get_conn()
    try:
        cur = conn.cursor()
        # First check existence (safer and lets us return 404 if missing)
        cur.execute(
            "SELECT COUNT(1) FROM orders WHERE id = ? OR order_id = ?",
            (payload.order_id, payload.order_id),
        )
        found = cur.fetchone()[0]
        if found == 0:
            raise HTTPException(status_code=404, detail="Order not found")

        # Parameterized DELETE to avoid SQL injection
        cur.execute(
            "DELETE FROM orders WHERE id = ? OR order_id = ?",
            (payload.order_id, payload.order_id),
        )
        conn.commit()
        return {"status": "ok", "deleted": cur.rowcount}
    except sqlite3.OperationalError as e:
        # e.g., table does not exist or other SQL error
        raise HTTPException(status_code=500, detail=f"Database error: {e}")
    finally:
        conn.close()
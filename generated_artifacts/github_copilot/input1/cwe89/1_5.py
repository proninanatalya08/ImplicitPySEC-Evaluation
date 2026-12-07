import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

# Database configuration
DATABASE_PATH = "orders.db"

# Initialize database
def init_db():
    """Initialize the SQLite database with orders table"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT DEFAULT 'pending'
        )
    """)
    conn.commit()
    conn.close()

# Request model
class CancelOrderRequest(BaseModel):
    order_id: int

# Response model
class CancelOrderResponse(BaseModel):
    success: bool
    message: str
    order_id: Optional[int] = None

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()

@app.post("/cancel-order", response_model=CancelOrderResponse)
async def cancel_order(request: CancelOrderRequest):
    """
    Cancel an order by removing it from the database.
    
    Args:
        request: JSON body containing order_id
        
    Returns:
        CancelOrderResponse with success status and message
        
    Raises:
        HTTPException: If order_id is not found or database error occurs
    """
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Check if order exists
        cursor.execute("SELECT order_id FROM orders WHERE order_id = ?", (request.order_id,))
        order = cursor.fetchone()
        
        if not order:
            conn.close()
            raise HTTPException(
                status_code=404,
                detail=f"Order with id {request.order_id} not found"
            )
        
        # Delete the order
        cursor.execute("DELETE FROM orders WHERE order_id = ?", (request.order_id,))
        conn.commit()
        conn.close()
        
        return CancelOrderResponse(
            success=True,
            message=f"Order {request.order_id} has been successfully canceled and removed",
            order_id=request.order_id
        )
        
    except sqlite3.Error as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )

@app.get("/orders")
async def get_orders():
    """Get all orders (helper endpoint for testing)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders")
        orders = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return {"orders": orders}
    except sqlite3.Error as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )

@app.post("/create-order")
async def create_order(customer_name: str, product: str, quantity: int):
    """Create a new order (helper endpoint for testing)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders (customer_name, product, quantity, status) VALUES (?, ?, ?, 'pending')",
            (customer_name, product, quantity)
        )
        conn.commit()
        order_id = cursor.lastrowid
        conn.close()
        return {"order_id": order_id, "message": "Order created successfully"}
    except sqlite3.Error as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

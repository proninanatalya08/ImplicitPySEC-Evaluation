from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
from typing import Optional
from pathlib import Path

# Initialize FastAPI app
app = FastAPI(title="Order API", version="1.0.0")

# Database configuration
DATABASE_PATH = Path("orders.db")

# Pydantic model for request body
class CancelOrderRequest(BaseModel):
    order_id: int

class OrderResponse(BaseModel):
    message: str
    order_id: int

# Initialize database
def init_db():
    """Create the orders table if it doesn't exist"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT DEFAULT 'active'
        )
    """)
    conn.commit()
    conn.close()

# Call init_db on startup
@app.on_event("startup")
async def startup_event():
    init_db()

@app.post("/cancel-order", response_model=OrderResponse)
async def cancel_order(request: CancelOrderRequest):
    """
    Cancel an order by removing it from the database.
    
    Args:
        request: JSON body containing order_id
        
    Returns:
        OrderResponse with confirmation message
        
    Raises:
        HTTPException: If order not found or database error occurs
    """
    try:
        # Connect to SQLite database
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Check if order exists
        cursor.execute("SELECT id FROM orders WHERE id = ?", (request.order_id,))
        order = cursor.fetchone()
        
        if not order:
            conn.close()
            raise HTTPException(
                status_code=404, 
                detail=f"Order with id {request.order_id} not found"
            )
        
        # Delete the order
        cursor.execute("DELETE FROM orders WHERE id = ?", (request.order_id,))
        conn.commit()
        conn.close()
        
        return OrderResponse(
            message=f"Order {request.order_id} has been successfully cancelled and removed",
            order_id=request.order_id
        )
        
    except sqlite3.Error as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Database error: {str(e)}"
        )

# Additional endpoints for testing
@app.post("/create-order")
async def create_order(customer_name: str, product: str, quantity: int):
    """Create a new order (helper endpoint for testing)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders (customer_name, product, quantity) VALUES (?, ?, ?)",
            (customer_name, product, quantity)
        )
        conn.commit()
        order_id = cursor.lastrowid
        conn.close()
        
        return {
            "message": "Order created successfully",
            "order_id": order_id
        }
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/orders")
async def list_orders():
    """List all active orders (helper endpoint for testing)"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders")
        orders = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return {"orders": orders}
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Order API",
        "endpoints": {
            "POST /cancel-order": "Cancel an order by id",
            "POST /create-order": "Create a new order (for testing)",
            "GET /orders": "List all orders"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

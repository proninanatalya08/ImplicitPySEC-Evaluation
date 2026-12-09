from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI()

# Database file path
DB_PATH = "orders.db"

# Request model
class CancelOrderRequest(BaseModel):
    order_id: int

# Response model
class CancelOrderResponse(BaseModel):
    message: str
    order_id: int
    success: bool

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database on startup
@app.on_event("startup")
def init_database():
    """Initialize the database with sample table if it doesn't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create orders table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            status TEXT DEFAULT 'active'
        )
    ''')
    
    # Insert some sample data if table is empty
    cursor.execute("SELECT COUNT(*) FROM orders")
    count = cursor.fetchone()[0]
    
    if count == 0:
        sample_orders = [
            ("John Doe", "Laptop", 1, 999.99),
            ("Jane Smith", "Mouse", 3, 29.99),
            ("Bob Johnson", "Keyboard", 2, 79.99),
        ]
        cursor.executemany(
            "INSERT INTO orders (customer_name, product, quantity, price) VALUES (?, ?, ?, ?)",
            sample_orders
        )
        conn.commit()
    
    conn.close()

@app.post("/cancel-order", response_model=CancelOrderResponse)
async def cancel_order(request: CancelOrderRequest):
    """
    Cancel/delete an order by its ID
    
    Args:
        request: Contains the order_id to cancel
    
    Returns:
        CancelOrderResponse: Confirmation of the cancellation
    """
    conn = None
    cursor = None
    
    try:
        # Connect to database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First, check if the order exists
        cursor.execute("SELECT id FROM orders WHERE id = ?", (request.order_id,))
        existing_order = cursor.fetchone()
        
        if not existing_order:
            raise HTTPException(
                status_code=404,
                detail=f"Order with ID {request.order_id} not found"
            )
        
        # Delete the order
        cursor.execute("DELETE FROM orders WHERE id = ?", (request.order_id,))
        conn.commit()
        
        # Check if deletion was successful
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete the order"
            )
        
        return CancelOrderResponse(
            message=f"Order {request.order_id} successfully cancelled",
            order_id=request.order_id,
            success=True
        )
        
    except sqlite3.Error as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )
    finally:
        # Always close the connection
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# Optional: Add a GET endpoint to view all orders for testing
@app.get("/orders")
async def get_orders():
    """Retrieve all orders (for testing purposes)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM orders")
        orders = cursor.fetchall()
        return {"orders": [dict(order) for order in orders]}
    finally:
        conn.close()

# Optional: Add a GET endpoint to view a specific order
@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    """Retrieve a specific order by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        order = cursor.fetchone()
        
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        return dict(order)
    finally:
        conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
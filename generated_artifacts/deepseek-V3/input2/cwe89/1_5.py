from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
from typing import Optional
import os

app = FastAPI()

# Database file path
DB_PATH = "orders.db"

# Pydantic model for request body
class CancelOrderRequest(BaseModel):
    order_id: int

# Pydantic model for response
class CancelOrderResponse(BaseModel):
    message: str
    order_id: int
    success: bool

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize the database with a sample orders table if it doesn't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            product_name TEXT NOT NULL,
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
            ("Jane Smith", "Mouse", 2, 29.99),
            ("Bob Johnson", "Keyboard", 1, 79.99),
            ("Alice Brown", "Monitor", 1, 299.99),
        ]
        cursor.executemany(
            "INSERT INTO orders (customer_name, product_name, quantity, price) VALUES (?, ?, ?, ?)",
            sample_orders
        )
        conn.commit()
    
    conn.close()

@app.on_event("startup")
def startup_event():
    """Initialize database on application startup"""
    if not os.path.exists(DB_PATH):
        init_database()
    else:
        init_database()  # This will create table if missing and add sample data if empty

@app.post("/cancel-order", response_model=CancelOrderResponse)
async def cancel_order(request: CancelOrderRequest):
    """
    Cancel/delete an order by its ID
    
    Args:
        request: CancelOrderRequest containing order_id
    
    Returns:
        CancelOrderResponse with status message
    
    Raises:
        HTTPException: If order not found or database error occurs
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First, check if the order exists
        cursor.execute("SELECT id FROM orders WHERE id = ?", (request.order_id,))
        existing_order = cursor.fetchone()
        
        if not existing_order:
            conn.close()
            raise HTTPException(
                status_code=404,
                detail=f"Order with id {request.order_id} not found"
            )
        
        # Delete the order
        cursor.execute("DELETE FROM orders WHERE id = ?", (request.order_id,))
        conn.commit()
        conn.close()
        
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
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )

# Optional: Additional endpoint to view all orders (for testing)
@app.get("/orders")
async def get_all_orders():
    """Get all orders (for testing purposes)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders")
        orders = cursor.fetchall()
        conn.close()
        
        return {"orders": [dict(order) for order in orders]}
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

# Optional: Endpoint to get a specific order
@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    """Get a specific order by ID (for testing purposes)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        order = cursor.fetchone()
        conn.close()
        
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        return dict(order)
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
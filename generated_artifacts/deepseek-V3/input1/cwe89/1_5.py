from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import os
from typing import Optional

app = FastAPI()

# Database file path
DB_PATH = "orders.db"

# Request model
class CancelOrderRequest(BaseModel):
    order_id: str  # Using str to handle various ID formats, change to int if needed

# Response model
class CancelOrderResponse(BaseModel):
    message: str
    order_id: str
    success: bool

# Database initialization function
def init_database():
    """Create the orders table if it doesn't exist"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create table with sample structure
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer_name TEXT NOT NULL,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT DEFAULT 'pending'
        )
    """)
    
    # Insert some sample data if table is empty
    cursor.execute("SELECT COUNT(*) FROM orders")
    if cursor.fetchone()[0] == 0:
        sample_orders = [
            ("ORD-001", "John Doe", "Laptop", 1, "pending"),
            ("ORD-002", "Jane Smith", "Mouse", 3, "pending"),
            ("ORD-003", "Bob Johnson", "Keyboard", 2, "completed")
        ]
        cursor.executemany(
            "INSERT INTO orders (order_id, customer_name, product, quantity, status) VALUES (?, ?, ?, ?, ?)",
            sample_orders
        )
        conn.commit()
    
    conn.close()

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_database()
    print(f"Database initialized at {DB_PATH}")

@app.post("/cancel-order", response_model=CancelOrderResponse)
async def cancel_order(request: CancelOrderRequest):
    """
    Cancel an order by removing it from the database
    
    Args:
        request: JSON body containing order_id
    
    Returns:
        CancelOrderResponse: Success message and order ID
    
    Raises:
        HTTPException: If order not found or database error occurs
    """
    order_id = request.order_id
    
    try:
        # Connect to the database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # First, check if the order exists
        cursor.execute("SELECT order_id FROM orders WHERE order_id = ?", (order_id,))
        existing_order = cursor.fetchone()
        
        if not existing_order:
            conn.close()
            raise HTTPException(
                status_code=404,
                detail=f"Order with ID '{order_id}' not found"
            )
        
        # Delete the order
        cursor.execute("DELETE FROM orders WHERE order_id = ?", (order_id,))
        conn.commit()
        
        # Check if deletion was successful
        if cursor.rowcount == 0:
            conn.close()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete the order"
            )
        
        conn.close()
        
        return CancelOrderResponse(
            message="Order cancelled successfully",
            order_id=order_id,
            success=True
        )
        
    except sqlite3.Error as e:
        # Handle database errors
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )
    except Exception as e:
        # Handle other unexpected errors
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )

@app.get("/orders")
async def get_all_orders():
    """
    Helper endpoint to view all orders (useful for testing)
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders")
        orders = cursor.fetchall()
        conn.close()
        
        return {"orders": orders}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/orders/{order_id}")
async def get_order(order_id: str):
    """
    Helper endpoint to view a specific order (useful for testing)
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        order = cursor.fetchone()
        conn.close()
        
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        return {"order": order}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
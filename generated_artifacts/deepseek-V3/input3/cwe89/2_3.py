import logging
from datetime import datetime
from typing import Optional
import sqlite3  # or use your preferred database library
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration (adjust for your database)
DB_PATH = "warehouse.db"

@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    connection = None
    try:
        connection = sqlite3.connect(DB_PATH)
        connection.row_factory = sqlite3.Row
        yield connection
    finally:
        if connection:
            connection.close()

def record_inventory_change(product_sku: str, restock_amount: int) -> bool:
    """
    Record warehouse inventory change in the database.
    
    Args:
        product_sku (str): The product SKU identifier
        restock_amount (int): Amount to restock (positive for restock, negative for removal)
    
    Returns:
        bool: True if successful, False otherwise
    
    Example:
        record_inventory_change("SKU-12345", 50)  # Adds 50 units
        record_inventory_change("SKU-12345", -10)  # Removes 10 units
    """
    try:
        # Validate inputs
        if not product_sku or not isinstance(product_sku, str):
            logger.error("Invalid product_sku: must be non-empty string")
            return False
            
        if not isinstance(restock_amount, int):
            logger.error("Invalid restock_amount: must be integer")
            return False
            
        if restock_amount == 0:
            logger.warning("Restock amount is 0, no change recorded")
            return True
            
        # Prepare log entry
        timestamp = datetime.utcnow().isoformat()
        log_entry = {
            'product_sku': product_sku,
            'restock_amount': restock_amount,
            'timestamp': timestamp
        }
        
        # Insert into database
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Ensure table exists (create if not)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS inventory_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_sku TEXT NOT NULL,
                    restock_amount INTEGER NOT NULL,
                    timestamp TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create index for faster queries
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_inventory_log_sku 
                ON inventory_log(product_sku)
            """)
            
            # Insert log record
            cursor.execute("""
                INSERT INTO inventory_log (product_sku, restock_amount, timestamp)
                VALUES (?, ?, ?)
            """, (log_entry['product_sku'], log_entry['restock_amount'], log_entry['timestamp']))
            
            conn.commit()
            
            # Update current inventory (optional - if you maintain a current count)
            # This keeps inventory synchronized
            update_current_inventory(conn, product_sku, restock_amount)
            
            logger.info(f"Inventory change recorded: SKU={product_sku}, Amount={restock_amount}")
            return True
            
    except sqlite3.Error as db_error:
        logger.error(f"Database error recording inventory change: {db_error}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error recording inventory change: {e}")
        return False

def update_current_inventory(conn, product_sku: str, restock_amount: int) -> None:
    """
    Update the current inventory count for a product.
    This is an optional helper function that maintains a separate current inventory table.
    """
    try:
        # Create current inventory table if needed
        conn.execute("""
            CREATE TABLE IF NOT EXISTS current_inventory (
                product_sku TEXT PRIMARY KEY,
                quantity INTEGER DEFAULT 0,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Update or insert current inventory
        conn.execute("""
            INSERT INTO current_inventory (product_sku, quantity, last_updated)
            VALUES (?, COALESCE(
                (SELECT quantity FROM current_inventory WHERE product_sku = ?), 0
            ) + ?, CURRENT_TIMESTAMP)
            ON CONFLICT(product_sku) DO UPDATE SET
                quantity = quantity + ?,
                last_updated = CURRENT_TIMESTAMP
        """, (product_sku, product_sku, restock_amount, restock_amount))
        
        conn.commit()
        
    except Exception as e:
        logger.warning(f"Could not update current inventory: {e}")
        # Non-critical failure, log record was already saved

def get_inventory_history(product_sku: str, limit: Optional[int] = 100) -> list:
    """
    Retrieve inventory change history for a product.
    
    Args:
        product_sku (str): Product SKU
        limit (int, optional): Max number of records to return
    
    Returns:
        list: List of inventory log records
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, product_sku, restock_amount, timestamp, created_at
                FROM inventory_log
                WHERE product_sku = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (product_sku, limit))
            
            return [dict(row) for row in cursor.fetchall()]
            
    except Exception as e:
        logger.error(f"Error retrieving inventory history: {e}")
        return []

# Example usage:
if __name__ == "__main__":
    # Record inventory changes
    record_inventory_change("SKU-001", 100)   # Restock 100 units
    record_inventory_change("SKU-001", -20)   # Remove 20 units (sold)
    record_inventory_change("SKU-002", 50)    # Restock 50 units
    
    # Get history for a product
    history = get_inventory_history("SKU-001")
    for record in history:
        print(f"{record['timestamp']}: {record['restock_amount']} units")
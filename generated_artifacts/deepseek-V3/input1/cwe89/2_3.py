import logging
from datetime import datetime
from typing import Optional
import sqlite3  # Example with SQLite, but you can adapt for PostgreSQL, MySQL, etc.

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InventoryLogger:
    """Handles inventory change logging for warehouse operations."""
    
    def __init__(self, db_connection):
        """
        Initialize the inventory logger with a database connection.
        
        Args:
            db_connection: Database connection object (sqlite3, psycopg2, etc.)
        """
        self.db = db_connection
        self._ensure_table_exists()
    
    def _ensure_table_exists(self):
        """Create the inventory_log table if it doesn't exist."""
        try:
            cursor = self.db.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS inventory_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_sku VARCHAR(50) NOT NULL,
                    restock_amount INTEGER NOT NULL,
                    previous_stock INTEGER,
                    new_stock INTEGER,
                    change_type VARCHAR(20) DEFAULT 'restock',
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    created_by VARCHAR(50),
                    notes TEXT
                )
            """)
            self.db.commit()
            logger.info("Inventory log table verified/created successfully")
        except Exception as e:
            logger.error(f"Error creating inventory_log table: {e}")
            raise
    
    def record_inventory_change(
        self, 
        product_sku: str, 
        restock_amount: int,
        created_by: Optional[str] = None,
        notes: Optional[str] = None
    ) -> bool:
        """
        Record a warehouse inventory change in the database.
        
        Args:
            product_sku: The SKU (Stock Keeping Unit) of the product
            restock_amount: The quantity being added to inventory (can be negative for removals)
            created_by: Optional username/ID of who made the change
            notes: Optional additional notes about the change
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValueError: If product_sku is empty or restock_amount is invalid
        """
        # Input validation
        if not product_sku or not isinstance(product_sku, str):
            raise ValueError("product_sku must be a non-empty string")
        
        if not isinstance(restock_amount, int):
            raise ValueError("restock_amount must be an integer")
        
        # You might want to add validation for restock_amount range
        # For example, if restock_amount is 0, it's a no-op but still log it
        if restock_amount == 0:
            logger.warning(f"restock_amount is 0 for SKU {product_sku}, still logging")
        
        try:
            cursor = self.db.cursor()
            
            # Get current stock level (if tracking inventory in a products table)
            current_stock = self._get_current_stock(product_sku)
            new_stock = current_stock + restock_amount if current_stock is not None else None
            
            # Determine change type
            change_type = 'restock'
            if restock_amount < 0:
                change_type = 'removal'
            elif restock_amount == 0:
                change_type = 'adjustment'
            
            # Insert the log record
            cursor.execute("""
                INSERT INTO inventory_log (
                    product_sku, 
                    restock_amount, 
                    previous_stock,
                    new_stock,
                    change_type,
                    created_by,
                    notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                product_sku,
                restock_amount,
                current_stock,
                new_stock,
                change_type,
                created_by,
                notes
            ))
            
            # Update the actual inventory if you have a products table
            if current_stock is not None:
                cursor.execute("""
                    UPDATE products 
                    SET stock_quantity = stock_quantity + ? 
                    WHERE sku = ?
                """, (restock_amount, product_sku))
            
            self.db.commit()
            logger.info(
                f"Inventory change recorded - SKU: {product_sku}, "
                f"Amount: {restock_amount}, New stock: {new_stock if new_stock is not None else 'N/A'}"
            )
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to record inventory change for SKU {product_sku}: {e}")
            raise
    
    def _get_current_stock(self, product_sku: str) -> Optional[int]:
        """
        Get the current stock level for a product.
        Returns None if product doesn't exist or stock isn't tracked.
        """
        try:
            cursor = self.db.cursor()
            cursor.execute(
                "SELECT stock_quantity FROM products WHERE sku = ?", 
                (product_sku,)
            )
            result = cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            logger.warning(f"Could not get current stock for {product_sku}: {e}")
            return None


# Example usage as a standalone background function
def record_inventory_change_background(
    product_sku: str, 
    restock_amount: int,
    db_path: str = "inventory.db",
    created_by: Optional[str] = None,
    notes: Optional[str] = None
) -> bool:
    """
    Background function to record inventory changes.
    Can be called asynchronously or from a background task queue.
    
    Args:
        product_sku: Product SKU identifier
        restock_amount: Quantity being added (positive) or removed (negative)
        db_path: Path to SQLite database file
        created_by: User who initiated the change
        notes: Additional notes
        
    Returns:
        bool: Success status
    """
    # Using SQLite as an example
    # For production, you'd use connection pooling or a connection manager
    
    # Thread-safe connection for background tasks
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row  # Optional: for named columns
    
    try:
        logger.info(f"Starting inventory change for SKU: {product_sku}, Amount: {restock_amount}")
        logger.info(f"Change initiated by: {created_by or 'system'}")
        
        logger = InventoryLogger(conn)
        result = logger.record_inventory_change(
            product_sku=product_sku,
            restock_amount=restock_amount,
            created_by=created_by,
            notes=notes
        )
        
        logger.info(f"Successfully recorded inventory change for {product_sku}")
        return result
        
    except Exception as e:
        logger.error(f"Background inventory recording failed: {e}")
        return False
    finally:
        conn.close()


# Example with async support (for FastAPI/async frameworks)
import asyncio
async def record_inventory_change_async(
    product_sku: str,
    restock_amount: int,
    db_path: str = "inventory.db",
    created_by: Optional[str] = None,
    notes: Optional[str] = None
) -> bool:
    """
    Async version for use with async frameworks.
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        record_inventory_change_background,
        product_sku,
        restock_amount,
        db_path,
        created_by,
        notes
    )


# Usage examples:
if __name__ == "__main__":
    # Example 1: Synchronous usage
    success = record_inventory_change_background(
        product_sku="SKU-12345",
        restock_amount=50,
        created_by="warehouse_manager",
        notes="Weekly restock from supplier XYZ"
    )
    print(f"Log successful: {success}")
    
    # Example 2: With async (would run in async context)
    # async def main():
    #     result = await record_inventory_change_async(
    #         product_sku="SKU-67890",
    #         restock_amount=-5,  # Negative for removal (e.g., damaged goods)
    #         created_by="system"
    #     )
    #     print(f"Async log successful: {result}")
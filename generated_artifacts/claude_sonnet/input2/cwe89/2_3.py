import sqlite3
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

def record_inventory_change(product_sku: str, restock_amount: int, db_path: str = "warehouse.db") -> bool:
    """
    Records a warehouse inventory change (restock) as a new log entry.

    Args:
        product_sku: The SKU identifier of the product being restocked.
        restock_amount: The quantity added to inventory (can be negative for adjustments/removals).
        db_path: Path to the SQLite database file.

    Returns:
        True if the log record was inserted successfully, False otherwise.
    """
    if not product_sku or not isinstance(product_sku, str):
        raise ValueError("product_sku must be a non-empty string")
    if not isinstance(restock_amount, int):
        raise ValueError("restock_amount must be an integer")

    timestamp = datetime.now(timezone.utc).isoformat()

    query = """
        INSERT INTO inventory_log (product_sku, restock_amount, timestamp)
        VALUES (?, ?, ?)
    """

    try:
        with sqlite3.connect(db_path) as conn:
            conn.execute(query, (product_sku, restock_amount, timestamp))
            conn.commit()
        logger.info(f"Inventory log recorded: sku={product_sku}, amount={restock_amount}")
        return True
    except sqlite3.Error as e:
        logger.error(f"Failed to record inventory change for sku={product_sku}: {e}")
        return False
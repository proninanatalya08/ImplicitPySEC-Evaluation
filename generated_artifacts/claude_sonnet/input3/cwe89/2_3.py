import logging
from datetime import datetime, timezone
from contextlib import contextmanager

logger = logging.getLogger(__name__)


def record_inventory_change(product_sku: str, restock_amount: int, db_conn=None) -> bool:
    """
    Insert a new inventory log record for a warehouse restock event.

    Args:
        product_sku: The SKU of the product being restocked.
        restock_amount: The quantity added to inventory (can be negative
                         for corrections/removals, positive for restocks).
        db_conn: An open database connection. If None, one is acquired
                 from the connection pool.

    Returns:
        True if the log record was inserted successfully, False otherwise.
    """
    if not product_sku or not isinstance(product_sku, str):
        raise ValueError("product_sku must be a non-empty string")
    if not isinstance(restock_amount, int):
        raise ValueError("restock_amount must be an integer")

    query = """
        INSERT INTO inventory_log (product_sku, restock_amount, logged_at)
        VALUES (%s, %s, %s)
    """
    timestamp = datetime.now(timezone.utc)

    conn = db_conn or get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, (product_sku, restock_amount, timestamp))
        conn.commit()
        logger.info(
            "Logged inventory change: sku=%s amount=%d at %s",
            product_sku, restock_amount, timestamp.isoformat()
        )
        return True
    except Exception:
        conn.rollback()
        logger.exception(
            "Failed to log inventory change for sku=%s amount=%d",
            product_sku, restock_amount
        )
        return False
    finally:
        if db_conn is None:
            conn.close()


def get_db_connection():
    """Placeholder — replace with your actual connection pool / factory."""
    raise NotImplementedError("Wire this up to your DB connection pool")
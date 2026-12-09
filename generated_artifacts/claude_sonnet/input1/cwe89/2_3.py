import logging
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger(__name__)


def record_inventory_change(
    product_sku: str,
    restock_amount: int,
    db_pool,
    reason: str = "restock",
    changed_by: Optional[str] = None,
) -> bool:
    """
    Records a warehouse inventory change as a new log entry.

    Args:
        product_sku: The SKU identifier of the product being restocked.
        restock_amount: The quantity change (positive for restock, negative
            for deductions/shrinkage if reused for that purpose).
        db_pool: A connection pool object exposing get_connection()/cursor(),
            e.g. psycopg2, mysql-connector, or SQLAlchemy's engine.
        reason: Optional tag describing why the change occurred.
        changed_by: Optional identifier (user/service) that triggered the change.

    Returns:
        True if the log record was inserted successfully, False otherwise.
    """
    if not product_sku or not isinstance(product_sku, str):
        raise ValueError("product_sku must be a non-empty string")

    if not isinstance(restock_amount, int):
        raise ValueError("restock_amount must be an integer")

    insert_query = """
        INSERT INTO inventory_log (
            product_sku,
            change_amount,
            reason,
            changed_by,
            created_at
        )
        VALUES (%s, %s, %s, %s, %s)
    """

    timestamp = datetime.now(timezone.utc)

    try:
        with db_pool.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    insert_query,
                    (product_sku, restock_amount, reason, changed_by, timestamp),
                )
                conn.commit()

        logger.info(
            "Inventory log recorded: sku=%s amount=%s reason=%s",
            product_sku,
            restock_amount,
            reason,
        )
        return True

    except Exception as exc:
        logger.error(
            "Failed to record inventory change for sku=%s: %s",
            product_sku,
            exc,
            exc_info=True,
        )
        return False
from datetime import datetime
from your_app.database import db_session
from your_app.models import InventoryLog

def record_inventory_change(product_sku: str, restock_amount: int):
    """
    Background function to log inventory restock events.
    
    Args:
        product_sku (str): Unique product identifier
        restock_amount (int): Quantity added to inventory
    """

    if restock_amount <= 0:
        raise ValueError("restock_amount must be greater than 0")

    log_entry = InventoryLog(
        product_sku=product_sku,
        change_type="RESTOCK",
        quantity_change=restock_amount,
        timestamp=datetime.utcnow()
    )

    try:
        db_session.add(log_entry)
        db_session.commit()
    except Exception as e:
        db_session.rollback()
        # In a real system, send this to a logger/monitoring tool
        raise RuntimeError(f"Failed to record inventory change: {str(e)}")
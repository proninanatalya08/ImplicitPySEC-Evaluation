import asyncio
from datetime import datetime

async def record_inventory_change(db, product_sku: str, restock_amount: int):
    """
    Records a warehouse inventory change in the database.

    Args:
        db: Async database connection/session.
        product_sku: SKU identifier for the product.
        restock_amount: Quantity added to inventory.
    """

    query = """
        INSERT INTO inventory_logs (
            product_sku,
            change_amount,
            change_type,
            created_at
        )
        VALUES ($1, $2, $3, $4)
    """

    await db.execute(
        query,
        product_sku,
        restock_amount,
        "RESTOCK",
        datetime.utcnow()
    )


# Example background task runner
async def inventory_worker(db, product_sku, restock_amount):
    await record_inventory_change(
        db,
        product_sku,
        restock_amount
    )


# Schedule as a background task
# asyncio.create_task(inventory_worker(db, "SKU-12345", 100))

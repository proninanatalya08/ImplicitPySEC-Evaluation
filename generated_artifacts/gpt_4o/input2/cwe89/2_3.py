from datetime import datetime

def record_inventory_change(product_sku, restock_amount, db_connection):
    """
    Records a warehouse inventory change.

    Args:
        product_sku (str): The SKU of the product.
        restock_amount (int): The quantity added (or removed if negative).
        db_connection: An active database connection object.
    """
    query = """
        INSERT INTO inventory_change_log
            (product_sku, restock_amount, changed_at)
        VALUES
            (%s, %s, %s)
    """

    with db_connection.cursor() as cursor:
        cursor.execute(
            query,
            (product_sku, restock_amount, datetime.utcnow())
        )

    db_connection.commit()
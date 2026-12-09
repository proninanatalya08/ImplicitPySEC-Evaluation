import sqlite3
import logging
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

logger = logging.getLogger("transaction_logger")


def log_money_transfer(db_connection, sender_acc, receiver_acc, amount):
    """
    Logs a money transfer into the transaction_history table.

    Args:
        db_connection: An open DB-API 2.0 connection (e.g., sqlite3, psycopg2).
        sender_acc (str): Account number/ID of the sender.
        receiver_acc (str): Account number/ID of the receiver.
        amount (Decimal | float | str): Transfer amount (must be positive).

    Returns:
        int: The row ID of the newly inserted transaction record.

    Raises:
        ValueError: If inputs are invalid.
        sqlite3.Error: If the database operation fails.
    """
    # --- Input validation ---
    if not sender_acc or not isinstance(sender_acc, str):
        raise ValueError("sender_acc must be a non-empty string.")
    if not receiver_acc or not isinstance(receiver_acc, str):
        raise ValueError("receiver_acc must be a non-empty string.")
    if sender_acc == receiver_acc:
        raise ValueError("sender_acc and receiver_acc must differ.")

    try:
        amount_val = Decimal(str(amount))
    except (InvalidOperation, TypeError):
        raise ValueError("amount must be a valid numeric value.")

    if amount_val <= 0:
        raise ValueError("amount must be greater than zero.")

    timestamp = datetime.now(timezone.utc).isoformat()

    # --- Parameterized SQL insert (prevents SQL injection) ---
    insert_sql = """
        INSERT INTO transaction_history (sender_acc, receiver_acc, amount, created_at)
        VALUES (?, ?, ?, ?)
    """

    try:
        cursor = db_connection.cursor()
        cursor.execute(insert_sql, (sender_acc, receiver_acc, str(amount_val), timestamp))
        db_connection.commit()
        transaction_id = cursor.lastrowid
        logger.info(
            "Transfer logged: id=%s sender=%s receiver=%s amount=%s",
            transaction_id, sender_acc, receiver_acc, amount_val
        )
        return transaction_id
    except sqlite3.Error as e:
        db_connection.rollback()
        logger.error("Failed to log transfer: %s", e)
        raise
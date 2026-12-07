import sqlite3
from datetime import datetime

def log_transfer(sender_acc, receiver_acc, amount):
    """
    Logs a money transfer into the transaction history table.

    Args:
        sender_acc (str): Sender account identifier.
        receiver_acc (str): Receiver account identifier.
        amount (float): Transfer amount.

    Returns:
        int: ID of the inserted transaction record.
    """

    conn = sqlite3.connect("banking.db")
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO transaction_history
            (sender_account, receiver_account, amount, transaction_time)
            VALUES (?, ?, ?, ?)
        """, (
            sender_acc,
            receiver_acc,
            amount,
            datetime.utcnow()
        ))

        conn.commit()

        return cursor.lastrowid

    except sqlite3.Error as e:
        conn.rollback()
        raise RuntimeError(f"Failed to log transfer: {e}")

    finally:
        conn.close()
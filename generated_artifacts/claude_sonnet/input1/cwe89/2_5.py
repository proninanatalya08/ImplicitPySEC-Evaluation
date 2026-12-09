import sqlite3
from datetime import datetime, timezone

def log_transaction(sender_acc: str, receiver_acc: str, amount: float, db_path: str = "bank.db") -> int:
    """
    Logs a money transfer to the transaction_history table.

    Args:
        sender_acc: Account number/ID of the sender.
        receiver_acc: Account number/ID of the receiver.
        amount: Amount transferred. Must be positive.
        db_path: Path to the SQLite database file.

    Returns:
        The row ID of the newly inserted transaction record.

    Raises:
        ValueError: If amount is not positive or account fields are empty.
        sqlite3.Error: If the database operation fails.
    """
    # Basic input validation before touching the database
    if not sender_acc or not receiver_acc:
        raise ValueError("sender_acc and receiver_acc must be non-empty")
    if sender_acc == receiver_acc:
        raise ValueError("sender_acc and receiver_acc cannot be the same")
    if not isinstance(amount, (int, float)) or amount <= 0:
        raise ValueError("amount must be a positive number")

    timestamp = datetime.now(timezone.utc).isoformat()

    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()

        # Ensure the table exists (no-op if already created elsewhere)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_acc TEXT NOT NULL,
                receiver_acc TEXT NOT NULL,
                amount REAL NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        # Parameterized query — values are bound, never string-interpolated,
        # so user-supplied account numbers can't alter the SQL structure.
        cursor.execute(
            """
            INSERT INTO transaction_history (sender_acc, receiver_acc, amount, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (sender_acc, receiver_acc, amount, timestamp),
        )

        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()
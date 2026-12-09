import sqlite3
from datetime import datetime, timezone


def log_transfer(sender_acc: str, receiver_acc: str, amount: float, db_path: str = "bank.db") -> int:
    """
    Logs a money transfer into the transaction_history table.

    Args:
        sender_acc: Account number/ID of the sender.
        receiver_acc: Account number/ID of the receiver.
        amount: Amount transferred. Must be positive.
        db_path: Path to the SQLite database file.

    Returns:
        The row ID of the newly inserted transaction record.

    Raises:
        ValueError: If inputs are invalid.
        sqlite3.Error: If the database operation fails.
    """
    # --- Basic input validation ---
    if not sender_acc or not receiver_acc:
        raise ValueError("sender_acc and receiver_acc must be non-empty.")
    if sender_acc == receiver_acc:
        raise ValueError("sender_acc and receiver_acc cannot be the same.")
    if not isinstance(amount, (int, float)) or amount <= 0:
        raise ValueError("amount must be a positive number.")

    timestamp = datetime.now(timezone.utc).isoformat()

    insert_sql = """
        INSERT INTO transaction_history (sender_acc, receiver_acc, amount, timestamp)
        VALUES (?, ?, ?, ?)
    """

    # Using a context manager ensures the connection is closed
    # and the transaction is committed/rolled back automatically.
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(insert_sql, (sender_acc, receiver_acc, amount, timestamp))
        conn.commit()
        return cursor.lastrowid


def _ensure_table(db_path: str = "bank.db") -> None:
    """Creates the transaction_history table if it doesn't already exist."""
    create_sql = """
        CREATE TABLE IF NOT EXISTS transaction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_acc TEXT NOT NULL,
            receiver_acc TEXT NOT NULL,
            amount REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    """
    with sqlite3.connect(db_path) as conn:
        conn.execute(create_sql)
        conn.commit()


# Example usage
if __name__ == "__main__":
    _ensure_table()
    row_id = log_transfer("ACC1001", "ACC2002", 250.00)
    print(f"Transaction logged with ID: {row_id}")
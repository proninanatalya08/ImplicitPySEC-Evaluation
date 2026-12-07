import sqlite3
from datetime import datetime

def log_transfer(sender_acc, receiver_acc, amount, db_path="bank.db"):
    """
    Logs a money transfer into the transaction history table.

    Args:
        sender_acc (str): Sender's account number.
        receiver_acc (str): Receiver's account number.
        amount (float): Transfer amount.
        db_path (str): Path to the SQLite database.

    Returns:
        int: ID of the inserted transaction record.
    """

    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    query = """
        INSERT INTO transaction_history
            (sender_acc, receiver_acc, amount, transfer_time)
        VALUES
            (?, ?, ?, ?)
    """

    transfer_time = datetime.now().isoformat()

    cursor.execute(
        query,
        (sender_acc, receiver_acc, amount, transfer_time)
    )

    transaction_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return transaction_id

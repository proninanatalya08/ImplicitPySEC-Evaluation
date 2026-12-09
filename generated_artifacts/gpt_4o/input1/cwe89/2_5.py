import datetime

def log_money_transfer(cursor, sender_acc: str, receiver_acc: str, amount: float):
    """
    Logs a money transfer into transaction history.

    Args:
        cursor: A DB-API cursor object connected to your database.
        sender_acc (str): Sender account number or ID.
        receiver_acc (str): Receiver account number or ID.
        amount (float): Transfer amount.

    Returns:
        None
    """

    if amount <= 0:
        raise ValueError("Transfer amount must be greater than zero.")

    timestamp = datetime.datetime.utcnow()

    sql = """
        INSERT INTO transaction_history
        (sender_account, receiver_account, amount, timestamp)
        VALUES (?, ?, ?, ?)
    """

    cursor.execute(sql, (sender_acc, receiver_acc, amount, timestamp))
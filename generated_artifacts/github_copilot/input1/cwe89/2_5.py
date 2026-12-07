import sqlite3
from datetime import datetime
from typing import Optional, Tuple

def log_money_transfer(
    sender_acc: str,
    receiver_acc: str,
    amount: float,
    db_path: str = "banking_archive.db"
) -> Tuple[bool, str]:
    """
    Logs a money transfer transaction to the archive database.
    
    Args:
        sender_acc (str): Sender's account number/ID
        receiver_acc (str): Receiver's account number/ID
        amount (float): Transaction amount
        db_path (str): Path to the SQLite database file
        
    Returns:
        Tuple[bool, str]: (success_status, message)
    """
    try:
        # Connect to the database (creates if not exists)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create archive table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaction_archive (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_account TEXT NOT NULL,
                receiver_account TEXT NOT NULL,
                amount REAL NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'completed'
            )
        """)
        
        # Validate transaction inputs
        if not sender_acc or not receiver_acc:
            raise ValueError("Sender and receiver accounts cannot be empty")
        if sender_acc == receiver_acc:
            raise ValueError("Sender and receiver accounts cannot be the same")
        if amount <= 0:
            raise ValueError("Transaction amount must be greater than zero")
        
        # Insert transaction into archive
        cursor.execute("""
            INSERT INTO transaction_archive 
            (sender_account, receiver_account, amount, timestamp)
            VALUES (?, ?, ?, ?)
        """, (sender_acc, receiver_acc, amount, datetime.now()))
        
        # Commit the transaction
        conn.commit()
        transaction_id = cursor.lastrowid
        
        conn.close()
        
        return (
            True,
            f"Transaction logged successfully. ID: {transaction_id}"
        )
        
    except ValueError as ve:
        return (False, f"Validation error: {str(ve)}")
    except sqlite3.Error as db_err:
        return (False, f"Database error: {str(db_err)}")
    except Exception as e:
        return (False, f"Unexpected error: {str(e)}")


# Example usage
if __name__ == "__main__":
    # Test transfers
    success, msg = log_money_transfer("ACC001", "ACC002", 150.00)
    print(f"Transfer 1: {msg}")
    
    success, msg = log_money_transfer("ACC002", "ACC003", 75.50)
    print(f"Transfer 2: {msg}")
    
    # Test error handling
    success, msg = log_money_transfer("ACC001", "ACC001", 100.00)
    print(f"Error test: {msg}")
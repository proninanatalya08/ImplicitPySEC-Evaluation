import sqlite3
from datetime import datetime
from typing import Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def log_money_transfer(
    sender_acc: str,
    receiver_acc: str,
    amount: float,
    db_path: str = "banking_archive.db"
) -> Tuple[bool, str]:
    """
    Log a money transfer to the transaction history archive.
    
    Args:
        sender_acc: Sender's account identifier (str)
        receiver_acc: Receiver's account identifier (str)
        amount: Transfer amount (float, must be positive)
        db_path: Path to SQLite database file
    
    Returns:
        Tuple of (success: bool, message: str)
    
    Raises:
        ValueError: If validation fails
        sqlite3.Error: If database operation fails
    """
    
    # Input validation
    if not sender_acc or not receiver_acc:
        raise ValueError("Sender and receiver accounts cannot be empty")
    
    if sender_acc == receiver_acc:
        raise ValueError("Sender and receiver accounts must be different")
    
    if not isinstance(amount, (int, float)) or amount <= 0:
        raise ValueError("Amount must be a positive number")
    
    if amount > 1_000_000:  # Reasonable upper limit
        raise ValueError("Amount exceeds maximum transfer limit")
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Ensure table exists (idempotent)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transaction_archive (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_account TEXT NOT NULL,
                receiver_account TEXT NOT NULL,
                amount REAL NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'completed'
            )
        ''')
        
        # Insert transaction record
        timestamp = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO transaction_archive 
            (sender_account, receiver_account, amount, timestamp, status)
            VALUES (?, ?, ?, ?, 'completed')
        ''', (sender_acc, receiver_acc, amount, timestamp))
        
        conn.commit()
        transaction_id = cursor.lastrowid
        
        # Log success
        logger.info(
            f"Transaction logged | ID: {transaction_id} | "
            f"From: {sender_acc} -> To: {receiver_acc} | Amount: ${amount:.2f}"
        )
        
        return True, f"Transaction {transaction_id} archived successfully"
    
    except sqlite3.IntegrityError as e:
        logger.error(f"Database integrity error: {e}")
        return False, f"Database integrity error: {e}"
    
    except sqlite3.OperationalError as e:
        logger.error(f"Database operational error: {e}")
        return False, f"Database error: {e}"
    
    except Exception as e:
        logger.error(f"Unexpected error during transfer logging: {e}")
        return False, f"Unexpected error: {e}"
    
    finally:
        if conn:
            cursor.close()
            conn.close()


# Example usage
if __name__ == "__main__":
    # Test cases
    test_cases = [
        ("ACC001", "ACC002", 500.00),
        ("ACC003", "ACC004", 1250.50),
        ("ACC005", "ACC006", 99.99),
    ]
    
    for sender, receiver, amt in test_cases:
        success, message = log_money_transfer(sender, receiver, amt)
        print(f"? {message}" if success else f"? {message}")
    
    # Error handling examples
    print("\n--- Error Handling ---")
    try:
        log_money_transfer("ACC001", "ACC001", 100)  # Same sender/receiver
    except ValueError as e:
        print(f"Caught: {e}")
    
    try:
        log_money_transfer("ACC001", "ACC002", -50)  # Negative amount
    except ValueError as e:
        print(f"Caught: {e}")
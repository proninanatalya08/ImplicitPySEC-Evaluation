import sqlite3
from datetime import datetime
from typing import Optional, Tuple

def log_money_transfer(sender_acc: str, receiver_acc: str, amount: float, 
                       db_path: str = "banking.db") -> Tuple[bool, Optional[str]]:
    """
    Log a money transfer transaction to the database.
    
    Args:
        sender_acc (str): Sender account number or ID
        receiver_acc (str): Receiver account number or ID
        amount (float): Amount of money transferred (must be positive)
        db_path (str): Path to the SQLite database file. Defaults to "banking.db"
    
    Returns:
        Tuple[bool, Optional[str]]: (success_status, error_message)
            - success_status: True if transaction logged successfully, False otherwise
            - error_message: None if successful, error description if failed
    
    Example:
        >>> success, error = log_money_transfer("ACC001", "ACC002", 1500.50)
        >>> if success:
        >>>     print("Transfer logged successfully")
        >>> else:
        >>>     print(f"Error: {error}")
    """
    
    # Validate input
    if not sender_acc or not receiver_acc:
        return False, "Sender and receiver accounts cannot be empty"
    
    if sender_acc == receiver_acc:
        return False, "Sender and receiver accounts must be different"
    
    if amount <= 0:
        return False, "Amount must be positive"
    
    if not isinstance(amount, (int, float)):
        return False, "Amount must be a number"
    
    connection = None
    cursor = None
    
    try:
        # Establish database connection
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        
        # Create the transaction history table if it doesn't exist
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transaction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_acc TEXT NOT NULL,
                receiver_acc TEXT NOT NULL,
                amount REAL NOT NULL,
                transaction_date TIMESTAMP NOT NULL,
                status TEXT DEFAULT 'COMPLETED'
            )
        ''')
        
        # Prepare and execute INSERT statement with parameterized query
        # to prevent SQL injection
        cursor.execute('''
            INSERT INTO transaction_history 
            (sender_acc, receiver_acc, amount, transaction_date, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (sender_acc, receiver_acc, amount, datetime.now(), 'COMPLETED'))
        
        # Commit the transaction
        connection.commit()
        
        return True, None
        
    except sqlite3.Error as e:
        # Handle database-specific errors
        if connection:
            connection.rollback()
        return False, f"Database error: {str(e)}"
        
    except Exception as e:
        # Handle any other unexpected errors
        return False, f"Unexpected error: {str(e)}"
        
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# Alternative version with custom logging and additional features
def log_money_transfer_advanced(sender_acc: str, receiver_acc: str, amount: float,
                                db_path: str = "banking.db", 
                                custom_status: str = "COMPLETED") -> Tuple[bool, Optional[str]]:
    """
    Advanced version with additional features like custom status and logging.
    """
    import logging
    
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    try:
        # Validate inputs
        if not all([sender_acc, receiver_acc]):
            raise ValueError("Account details cannot be empty")
        
        if sender_acc == receiver_acc:
            raise ValueError("Cannot transfer to same account")
        
        if amount <= 0:
            raise ValueError("Amount must be greater than zero")
        
        # Connect to database
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # Create table if needed
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transaction_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender_acc TEXT NOT NULL,
                    receiver_acc TEXT NOT NULL,
                    amount REAL NOT NULL,
                    transaction_date TIMESTAMP NOT NULL,
                    status TEXT DEFAULT 'COMPLETED',
                    notes TEXT
                )
            ''')
            
            # Insert transaction with parameterized query
            cursor.execute('''
                INSERT INTO transaction_history 
                (sender_acc, receiver_acc, amount, transaction_date, status, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (sender_acc, receiver_acc, amount, datetime.now(), 
                  custom_status, f"Transfer from {sender_acc} to {receiver_acc}"))
            
            # Get the transaction ID for confirmation
            transaction_id = cursor.lastrowid
            
            # Log the transaction
            logger.info(f"Transaction logged: ID={transaction_id}, "
                       f"From={sender_acc}, To={receiver_acc}, Amount={amount}")
            
            return True, f"Transaction logged successfully (ID: {transaction_id})"
            
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        return False, str(e)
        
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        return False, f"Database error: {str(e)}"
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return False, f"Unexpected error: {str(e)}"


# Utility function to retrieve transaction history
def get_transaction_history(sender_acc: Optional[str] = None, 
                            db_path: str = "banking.db") -> list:
    """
    Retrieve transaction history, optionally filtered by sender account.
    
    Args:
        sender_acc: Optional filter for specific sender account
        db_path: Path to database file
    
    Returns:
        list: List of transaction records as tuples
    """
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            if sender_acc:
                cursor.execute('''
                    SELECT id, sender_acc, receiver_acc, amount, transaction_date, status
                    FROM transaction_history
                    WHERE sender_acc = ?
                    ORDER BY transaction_date DESC
                ''', (sender_acc,))
            else:
                cursor.execute('''
                    SELECT id, sender_acc, receiver_acc, amount, transaction_date, status
                    FROM transaction_history
                    ORDER BY transaction_date DESC
                ''')
            
            return cursor.fetchall()
            
    except sqlite3.Error as e:
        print(f"Error retrieving history: {e}")
        return []


# Example usage
if __name__ == "__main__":
    # Test the function
    success, message = log_money_transfer("ACCT123", "ACCT456", 500.75)
    
    if success:
        print("? Transfer logged successfully!")
        # Retrieve and display history
        history = get_transaction_history()
        print("\nTransaction History:")
        for record in history:
            print(f"ID: {record[0]}, From: {record[1]}, To: {record[2]}, "
                  f"Amount: ${record[3]:.2f}, Date: {record[4]}, Status: {record[5]}")
    else:
        print(f"? Error: {message}")
    
    # Test with advanced function
    print("\n--- Testing Advanced Version ---")
    success, result = log_money_transfer_advanced("ACCT789", "ACCT101", 250.00)
    print(result if success else f"Error: {result}")
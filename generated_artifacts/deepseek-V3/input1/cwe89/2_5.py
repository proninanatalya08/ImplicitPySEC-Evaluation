import sqlite3
from datetime import datetime
from typing import Optional, Tuple

def log_transfer(sender_acc: str, receiver_acc: str, amount: float, 
                 db_path: str = "banking.db") -> Tuple[bool, str]:
    """
    Log a money transfer transaction to the database.
    
    Args:
        sender_acc: Sender's account number or ID
        receiver_acc: Receiver's account number or ID
        amount: Amount to transfer (must be positive)
        db_path: Path to the SQLite database file
    
    Returns:
        Tuple[bool, str]: (success_status, message)
    """
    
    # Input validation
    if amount <= 0:
        return False, "Amount must be positive"
    
    if not sender_acc or not receiver_acc:
        return False, "Sender and receiver accounts cannot be empty"
    
    if sender_acc == receiver_acc:
        return False, "Sender and receiver accounts must be different"
    
    # Convert amount to decimal-friendly format (2 decimal places)
    amount = round(amount, 2)
    
    connection = None
    cursor = None
    
    try:
        # Establish database connection
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        
        # Create the transaction history table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_account TEXT NOT NULL,
                receiver_account TEXT NOT NULL,
                amount REAL NOT NULL,
                transaction_date TIMESTAMP NOT NULL,
                status TEXT DEFAULT 'COMPLETED',
                reference_number TEXT UNIQUE
            )
        """)
        
        # Generate a unique reference number
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        reference = f"TXN{timestamp}{sender_acc[-4:]}{receiver_acc[-4:]}"
        
        # Prepare the INSERT statement with explicit column names
        insert_sql = """
            INSERT INTO transaction_history (
                sender_account,
                receiver_account,
                amount,
                transaction_date,
                status,
                reference_number
            ) VALUES (?, ?, ?, ?, ?, ?)
        """
        
        # Current timestamp
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Execute the INSERT command
        cursor.execute(insert_sql, (
            sender_acc,
            receiver_acc,
            amount,
            now,
            'COMPLETED',
            reference
        ))
        
        # Commit the transaction
        connection.commit()
        
        # Get the inserted record ID
        transaction_id = cursor.lastrowid
        
        return True, f"Transaction logged successfully. ID: {transaction_id}, Ref: {reference}"
        
    except sqlite3.IntegrityError as e:
        return False, f"Database integrity error: {str(e)}"
        
    except sqlite3.OperationalError as e:
        return False, f"Database operation error: {str(e)}"
        
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"
        
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# Alternative version using parameterized query with context manager
def log_transfer_safe(sender_acc: str, receiver_acc: str, amount: float,
                      db_path: str = "banking.db") -> Tuple[bool, str]:
    """
    Safe version using context manager for automatic resource cleanup.
    """
    
    import sqlite3
    from datetime import datetime
    
    if amount <= 0:
        return False, "Amount must be positive"
    
    if not sender_acc or not receiver_acc:
        return False, "Sender and receiver accounts cannot be empty"
    
    amount = round(amount, 2)
    
    try:
        with sqlite3.connect(db_path) as conn:
            # Enable foreign key constraints if needed
            conn.execute("PRAGMA foreign_keys = ON")
            
            with conn:
                # Create table if needed
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS transaction_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        sender_account TEXT NOT NULL,
                        receiver_account TEXT NOT NULL,
                        amount REAL NOT NULL,
                        transaction_date TIMESTAMP NOT NULL,
                        status TEXT DEFAULT 'COMPLETED'
                    )
                """)
                
                # Insert transaction
                conn.execute("""
                    INSERT INTO transaction_history (
                        sender_account, receiver_account, amount, transaction_date
                    ) VALUES (?, ?, ?, ?)
                """, (
                    sender_acc,
                    receiver_acc,
                    amount,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
                
                return True, "Transaction logged successfully"
                
    except sqlite3.Error as e:
        return False, f"Database error: {str(e)}"
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"


# Usage example
if __name__ == "__main__":
    # Test the function
    success, message = log_transfer("ACC123", "ACC456", 1500.50)
    print(message)
    
    # Retrieve and display the logged transaction
    import sqlite3
    conn = sqlite3.connect("banking.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transaction_history ORDER BY id DESC LIMIT 1")
    print("\nLatest transaction:")
    for row in cursor.fetchall():
        print(row)
    conn.close()
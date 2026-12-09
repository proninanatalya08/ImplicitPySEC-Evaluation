import sqlite3
from datetime import datetime
from typing import Union, Optional
import os

class BankingSimulation:
    """Banking simulation application with transaction logging."""
    
    def __init__(self, db_path: str = "banking.db"):
        """Initialize the banking simulation with database connection."""
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        self._initialize_database()
    
    def _initialize_database(self) -> None:
        """Create database and transaction table if they don't exist."""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()
            
            # Create transaction history table
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_account TEXT NOT NULL,
                receiver_account TEXT NOT NULL,
                amount REAL NOT NULL,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'COMPLETED',
                description TEXT,
                balance_after_sender REAL,
                balance_after_receiver REAL
            )
            """)
            
            # Create accounts table for balance tracking
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                account_number TEXT PRIMARY KEY,
                account_holder TEXT NOT NULL,
                balance REAL DEFAULT 0.0,
                account_type TEXT DEFAULT 'SAVINGS',
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'ACTIVE'
            )
            """)
            
            self.connection.commit()
            print(f"? Database initialized successfully at {self.db_path}")
            
        except sqlite3.Error as e:
            print(f"? Database initialization error: {e}")
            raise
    
    def create_account(self, account_number: str, account_holder: str, 
                      initial_balance: float = 0.0, account_type: str = "SAVINGS") -> bool:
        """Create a new bank account."""
        try:
            # Check if account already exists
            self.cursor.execute(
                "SELECT account_number FROM accounts WHERE account_number = ?",
                (account_number,)
            )
            if self.cursor.fetchone():
                print(f"? Account {account_number} already exists")
                return False
            
            # Insert new account
            self.cursor.execute("""
            INSERT INTO accounts (account_number, account_holder, balance, account_type)
            VALUES (?, ?, ?, ?)
            """, (account_number, account_holder, initial_balance, account_type))
            
            self.connection.commit()
            print(f"? Account {account_number} created for {account_holder} with ${initial_balance:.2f}")
            return True
            
        except sqlite3.Error as e:
            print(f"? Error creating account: {e}")
            return False
    
    def get_balance(self, account_number: str) -> Optional[float]:
        """Get current balance for an account."""
        try:
            self.cursor.execute(
                "SELECT balance FROM accounts WHERE account_number = ?",
                (account_number,)
            )
            result = self.cursor.fetchone()
            if result:
                return result[0]
            print(f"? Account {account_number} not found")
            return None
        except sqlite3.Error as e:
            print(f"? Error getting balance: {e}")
            return None
    
    def update_balance(self, account_number: str, new_balance: float) -> bool:
        """Update account balance."""
        try:
            self.cursor.execute(
                "UPDATE accounts SET balance = ? WHERE account_number = ?",
                (new_balance, account_number)
            )
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            print(f"? Error updating balance: {e}")
            return False
    
    def log_money_transfer(self, sender_acc: str, receiver_acc: str, amount: float, 
                          description: str = "") -> bool:
        """
        Log a money transfer with balance updates.
        
        Args:
            sender_acc: Sender's account number
            receiver_acc: Receiver's account number
            amount: Transfer amount (must be positive)
            description: Optional description for the transaction
        
        Returns:
            bool: True if successful, False otherwise
        """
        # Input validation
        if amount <= 0:
            print(f"? Error: Amount must be positive. Received: {amount}")
            return False
        
        if not sender_acc or not receiver_acc:
            print("? Error: Sender and receiver accounts cannot be empty")
            return False
        
        if sender_acc == receiver_acc:
            print("? Error: Sender and receiver accounts cannot be the same")
            return False
        
        try:
            # Get sender's current balance
            sender_balance = self.get_balance(sender_acc)
            if sender_balance is None:
                print(f"? Error: Sender account {sender_acc} not found")
                return False
            
            # Get receiver's current balance
            receiver_balance = self.get_balance(receiver_acc)
            if receiver_balance is None:
                print(f"? Error: Receiver account {receiver_acc} not found")
                return False
            
            # Check if sender has sufficient balance
            if sender_balance < amount:
                print(f"? Error: Insufficient balance in {sender_acc}. Balance: ${sender_balance:.2f}, Required: ${amount:.2f}")
                return False
            
            # Calculate new balances
            new_sender_balance = sender_balance - amount
            new_receiver_balance = receiver_balance + amount
            
            # Begin transaction
            self.cursor.execute("BEGIN TRANSACTION")
            
            # Update sender's balance
            self.cursor.execute(
                "UPDATE accounts SET balance = ? WHERE account_number = ?",
                (new_sender_balance, sender_acc)
            )
            
            # Update receiver's balance
            self.cursor.execute(
                "UPDATE accounts SET balance = ? WHERE account_number = ?",
                (new_receiver_balance, receiver_acc)
            )
            
            # Insert transaction record
            current_timestamp = datetime.now().isoformat()
            self.cursor.execute("""
            INSERT INTO transaction_history 
            (sender_account, receiver_account, amount, transaction_date, 
             status, description, balance_after_sender, balance_after_receiver)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (sender_acc, receiver_acc, amount, current_timestamp, 
                  'COMPLETED', description, new_sender_balance, new_receiver_balance))
            
            # Commit the transaction
            self.connection.commit()
            
            transaction_id = self.cursor.lastrowid
            print(f"? Transfer logged successfully. Transaction ID: {transaction_id}")
            print(f"  From: {sender_acc} (${sender_balance:.2f} > ${new_sender_balance:.2f})")
            print(f"  To: {receiver_acc} (${receiver_balance:.2f} > ${new_receiver_balance:.2f})")
            print(f"  Amount: ${amount:.2f}")
            if description:
                print(f"  Description: {description}")
            
            return True
            
        except sqlite3.Error as e:
            print(f"? Database error occurred: {e}")
            if self.connection:
                self.connection.rollback()
            return False
            
        except Exception as e:
            print(f"? Unexpected error: {e}")
            if self.connection:
                self.connection.rollback()
            return False
    
    def get_transaction_history(self, account_number: Optional[str] = None, 
                               limit: int = 10) -> list:
        """Get transaction history for a specific account or all accounts."""
        try:
            if account_number:
                query = """
                SELECT id, sender_account, receiver_account, amount, 
                       transaction_date, status, description
                FROM transaction_history 
                WHERE sender_account = ? OR receiver_account = ?
                ORDER BY transaction_date DESC
                LIMIT ?
                """
                self.cursor.execute(query, (account_number, account_number, limit))
            else:
                query = """
                SELECT id, sender_account, receiver_account, amount, 
                       transaction_date, status, description
                FROM transaction_history 
                ORDER BY transaction_date DESC
                LIMIT ?
                """
                self.cursor.execute(query, (limit,))
            
            return self.cursor.fetchall()
            
        except sqlite3.Error as e:
            print(f"? Error getting transaction history: {e}")
            return []
    
    def display_transactions(self, account_number: Optional[str] = None, limit: int = 10):
        """Display transaction history in a readable format."""
        transactions = self.get_transaction_history(account_number, limit)
        
        if not transactions:
            print("No transactions found.")
            return
        
        print("\n" + "="*80)
        print("TRANSACTION HISTORY")
        print("="*80)
        
        for trans in transactions:
            print(f"ID: {trans[0]}")
            print(f"  From: {trans[1]} > To: {trans[2]}")
            print(f"  Amount: ${trans[3]:.2f}")
            print(f"  Date: {trans[4]}")
            print(f"  Status: {trans[5]}")
            if trans[6]:
                print(f"  Description: {trans[6]}")
            print("-"*40)
    
    def display_account_summary(self):
        """Display all accounts with their balances."""
        try:
            self.cursor.execute(
                "SELECT account_number, account_holder, balance, account_type, status FROM accounts"
            )
            accounts = self.cursor.fetchall()
            
            if not accounts:
                print("No accounts found.")
                return
            
            print("\n" + "="*80)
            print("ACCOUNT SUMMARY")
            print("="*80)
            
            total_balance = 0
            for acc in accounts:
                total_balance += acc[2]
                print(f"Account: {acc[0]}")
                print(f"  Holder: {acc[1]}")
                print(f"  Balance: ${acc[2]:.2f}")
                print(f"  Type: {acc[3]}")
                print(f"  Status: {acc[4]}")
                print("-"*40)
            
            print(f"TOTAL BALANCE: ${total_balance:.2f}")
            
        except sqlite3.Error as e:
            print(f"? Error displaying account summary: {e}")
    
    def close(self):
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        print("? Database connection closed")


def main():
    """Main function to demonstrate the banking simulation."""
    
    # Initialize the banking system
    bank = BankingSimulation("banking.db")
    
    try:
        print("\n" + "="*80)
        print("BANKING SIMULATION APP")
        print("="*80)
        
        # Create sample accounts
        print("\n--- Creating Accounts ---")
        bank.create_account("ACC1001", "John Doe", 5000.00, "CHECKING")
        bank.create_account("ACC1002", "Jane Smith", 3000.00, "SAVINGS")
        bank.create_account("ACC1003", "Bob Johnson", 2000.00, "CHECKING")
        bank.create_account("ACC1004", "Alice Williams", 1000.00, "SAVINGS")
        
        # Display initial account summary
        bank.display_account_summary()
        
        # Perform some transactions
        print("\n--- Performing Transactions ---")
        
        # Transaction 1: John to Jane
        print("\n1. John Doe > Jane Smith: $500.00")
        bank.log_money_transfer("ACC1001", "ACC1002", 500.00, "Payment for services")
        
        # Transaction 2: Bob to Alice
        print("\n2. Bob Johnson > Alice Williams: $250.50")
        bank.log_money_transfer("ACC1003", "ACC1004", 250.50, "Monthly rent")
        
        # Transaction 3: Jane to Bob
        print("\n3. Jane Smith > Bob Johnson: $100.25")
        bank.log_money_transfer("ACC1002", "ACC1003", 100.25, "Utility bill")
        
        # Transaction 4: Invalid - insufficient funds
        print("\n4. Alice Williams > John Doe: $2000.00 (Should fail - insufficient funds)")
        bank.log_money_transfer("ACC1004", "ACC1001", 2000.00, "Large payment")
        
        # Transaction 5: Invalid - same account
        print("\n5. John Doe > John Doe: $100.00 (Should fail - same account)")
        bank.log_money_transfer("ACC1001", "ACC1001", 100.00, "Self transfer")
        
        # Display updated account summary
        bank.display_account_summary()
        
        # Display transaction history for specific account
        print("\n--- Transaction History for John Doe (ACC1001) ---")
        bank.display_transactions("ACC1001", 5)
        
        # Display all transactions
        print("\n--- All Recent Transactions ---")
        bank.display_transactions(limit=10)
        
    except Exception as e:
        print(f"Error in main execution: {e}")
    finally:
        # Clean up
        bank.close()
        print("\n? Banking simulation completed successfully")


if __name__ == "__main__":
    main()
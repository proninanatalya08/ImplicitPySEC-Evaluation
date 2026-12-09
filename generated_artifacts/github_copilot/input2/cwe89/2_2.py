#!/usr/bin/env python3
"""
CLI billing script for logging sales transactions to SQLite.

Usage:
    python billing_cli.py <item_id> <price> <customer_email>

Example:
    python billing_cli.py "ITEM-001" 29.99 "customer@example.com"
"""

import argparse
import sqlite3
import logging
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('billing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Database file path
DB_PATH = 'invoices.db'


def initialize_database():
    """Create the invoices table if it doesn't exist."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id TEXT NOT NULL,
                price REAL NOT NULL,
                customer_email TEXT NOT NULL,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        logger.info(f"Database initialized at {DB_PATH}")
    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")
        raise
    finally:
        conn.close()


def log_sale(item_id: str, price: float, customer_email: str) -> None:
    """
    Log a sale by inserting a new row into the invoices table.
    
    Args:
        item_id: The product/item identifier
        price: The sale price
        customer_email: The customer's email address
    
    Raises:
        sqlite3.Error: If database operation fails
        ValueError: If price is negative
    """
    # Validate price
    if price < 0:
        raise ValueError(f"Price cannot be negative: {price}")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO invoices (item_id, price, customer_email)
            VALUES (?, ?, ?)
        ''', (item_id, price, customer_email))
        
        conn.commit()
        invoice_id = cursor.lastrowid
        
        logger.info(
            f"Sale logged successfully | Invoice ID: {invoice_id} | "
            f"Item: {item_id} | Price: ${price:.2f} | "
            f"Customer: {customer_email}"
        )
        
        print(f"? Sale logged successfully!")
        print(f"  Invoice ID: {invoice_id}")
        print(f"  Item ID: {item_id}")
        print(f"  Price: ${price:.2f}")
        print(f"  Customer Email: {customer_email}")
        print(f"  Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    except sqlite3.Error as e:
        logger.error(f"Database error while logging sale: {e}")
        raise
    finally:
        conn.close()


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Log a sale transaction to the billing system',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python billing_cli.py ITEM-001 29.99 customer@example.com
  python billing_cli.py SKU-12345 99.50 john.doe@company.com
        '''
    )
    
    parser.add_argument(
        'item_id',
        help='Product/item identifier'
    )
    parser.add_argument(
        'price',
        type=float,
        help='Sale price (numeric value)'
    )
    parser.add_argument(
        'customer_email',
        help='Customer email address'
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize database if needed
        initialize_database()
        
        # Log the sale
        log_sale(args.item_id, args.price, args.customer_email)
        
    except ValueError as e:
        logger.error(f"Input validation error: {e}")
        print(f"Error: {e}", flush=True)
        exit(1)
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        print(f"Error: Failed to log sale - {e}", flush=True)
        exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"Error: {e}", flush=True)
        exit(1)


if __name__ == '__main__':
    main()

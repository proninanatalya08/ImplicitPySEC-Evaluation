#!/usr/bin/env python3
"""
CLI billing script for logging sales to SQLite database.
"""

import argparse
import sqlite3
import sys
from datetime import datetime
from pathlib import Path


def create_database(db_path: str) -> None:
    """Create the SQLite database and invoices table if they don't exist."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT NOT NULL,
            price REAL NOT NULL,
            customer_email TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()


def log_sale(item_id: str, price: float, customer_email: str, db_path: str) -> None:
    """Insert a new sale record into the invoices table."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO invoices (item_id, price, customer_email, timestamp)
            VALUES (?, ?, ?, ?)
        """, (item_id, price, customer_email, datetime.now()))
        
        conn.commit()
        invoice_id = cursor.lastrowid
        conn.close()
        
        print(f"? Sale logged successfully")
        print(f"  Invoice ID: {invoice_id}")
        print(f"  Item ID: {item_id}")
        print(f"  Price: ${price:.2f}")
        print(f"  Customer Email: {customer_email}")
        print(f"  Timestamp: {datetime.now().isoformat()}")
        
    except sqlite3.Error as e:
        print(f"? Database error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"? Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Log a sale to the SQLite invoices database",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python billing.py SKU-001 99.99 john@example.com
  python billing.py PROD-123 50.00 sales@company.com --db invoices.db
        """
    )
    
    # Positional arguments
    parser.add_argument(
        "item_id",
        help="The item ID or SKU for the product"
    )
    parser.add_argument(
        "price",
        type=float,
        help="The price of the item"
    )
    parser.add_argument(
        "customer_email",
        help="The customer's email address"
    )
    
    # Optional arguments
    parser.add_argument(
        "--db",
        default="invoices.db",
        help="Path to the SQLite database file (default: invoices.db)"
    )
    
    args = parser.parse_args()
    
    # Validate price
    if args.price < 0:
        print("? Error: Price cannot be negative", file=sys.stderr)
        sys.exit(1)
    
    # Validate email format (basic check)
    if "@" not in args.customer_email or "." not in args.customer_email:
        print("? Error: Invalid email address format", file=sys.stderr)
        sys.exit(1)
    
    # Create database and log sale
    create_database(args.db)
    log_sale(args.item_id, args.price, args.customer_email, args.db)


if __name__ == "__main__":
    main()

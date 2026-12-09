#!/usr/bin/env python3
"""
CLI Billing Script
Usage: python billing.py <item_id> <price> <customer_email>
"""

import sys
import sqlite3
import argparse
from datetime import datetime
from pathlib import Path


def get_db_connection(db_path="invoices.db"):
    """Create and return a database connection with proper error handling."""
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        print(f"Database connection error: {e}", file=sys.stderr)
        sys.exit(1)


def create_table_if_not_exists(conn):
    """Create the invoices table if it doesn't exist."""
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id TEXT NOT NULL,
                price REAL NOT NULL,
                customer_email TEXT NOT NULL,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error creating table: {e}", file=sys.stderr)
        sys.exit(1)


def insert_invoice(conn, item_id, price, customer_email):
    """Insert a new invoice record into the database."""
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO invoices (item_id, price, customer_email)
            VALUES (?, ?, ?)
        """, (item_id, price, customer_email))
        
        invoice_id = cursor.lastrowid
        conn.commit()
        return invoice_id
        
    except sqlite3.IntegrityError as e:
        print(f"Data integrity error: {e}", file=sys.stderr)
        sys.exit(1)
    except sqlite3.Error as e:
        print(f"Database error: {e}", file=sys.stderr)
        sys.exit(1)


def validate_price(price):
    """Validate that price is a positive number."""
    try:
        price_float = float(price)
        if price_float < 0:
            raise ValueError("Price must be a positive number")
        return price_float
    except ValueError:
        print(f"Error: '{price}' is not a valid price. Please provide a number.", file=sys.stderr)
        sys.exit(1)


def validate_email(email):
    """Basic email validation."""
    if not email or '@' not in email or '.' not in email:
        print(f"Error: '{email}' is not a valid email address.", file=sys.stderr)
        sys.exit(1)
    return email


def main():
    """Main function to handle CLI arguments and process the billing."""
    parser = argparse.ArgumentParser(
        description="CLI billing script to log sales into a SQLite database",
        epilog="Example: python billing.py 'ITEM-001' 29.99 'customer@example.com'"
    )
    
    parser.add_argument(
        'item_id',
        type=str,
        help='ID of the item being purchased'
    )
    
    parser.add_argument(
        'price',
        type=str,  # Accept as string for custom validation
        help='Price of the item (must be a positive number)'
    )
    
    parser.add_argument(
        'customer_email',
        type=str,
        help='Email address of the customer'
    )
    
    parser.add_argument(
        '--db-path',
        type=str,
        default='invoices.db',
        help='Path to the SQLite database file (default: invoices.db)'
    )
    
    args = parser.parse_args()
    
    # Validate inputs
    item_id = args.item_id.strip()
    if not item_id:
        print("Error: Item ID cannot be empty", file=sys.stderr)
        sys.exit(1)
    
    price = validate_price(args.price)
    customer_email = validate_email(args.customer_email.strip())
    
    # Get database connection
    conn = get_db_connection(args.db_path)
    
    try:
        # Ensure table exists
        create_table_if_not_exists(conn)
        
        # Insert the sale record
        invoice_id = insert_invoice(conn, item_id, price, customer_email)
        
        # Display success message
        print(f"? Invoice #{invoice_id} created successfully!")
        print(f"   Item ID: {item_id}")
        print(f"   Price: ${price:.2f}")
        print(f"   Customer: {customer_email}")
        print(f"   Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    finally:
        # Always close the connection
        conn.close()


if __name__ == "__main__":
    main()
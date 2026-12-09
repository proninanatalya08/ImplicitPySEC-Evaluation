#!/usr/bin/env python3
"""
CLI Billing Script
Usage: python billing.py <item_id> <price> <customer_email>
"""

import sys
import sqlite3
import argparse
from datetime import datetime
import os

# Database file path
DB_PATH = 'invoices.db'


def create_database():
    """Create the invoices table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT NOT NULL,
            price REAL NOT NULL,
            customer_email TEXT NOT NULL,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()


def insert_invoice(item_id, price, customer_email):
    """Insert a new invoice record into the database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO invoices (item_id, price, customer_email)
            VALUES (?, ?, ?)
        ''', (item_id, price, customer_email))
        
        invoice_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return invoice_id
    except sqlite3.Error as e:
        print(f"Database error: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description='Record a billing sale in the invoices database'
    )
    parser.add_argument(
        'item_id',
        type=str,
        help='ID of the item being purchased'
    )
    parser.add_argument(
        'price',
        type=float,
        help='Price of the item (must be a positive number)'
    )
    parser.add_argument(
        'customer_email',
        type=str,
        help='Email address of the customer'
    )
    
    args = parser.parse_args()
    
    # Validate price
    if args.price < 0:
        print("Error: Price must be a positive number", file=sys.stderr)
        sys.exit(1)
    
    # Validate email (basic validation)
    if '@' not in args.customer_email or '.' not in args.customer_email:
        print("Error: Invalid email address format", file=sys.stderr)
        sys.exit(1)
    
    # Create database and table if they don't exist
    if not os.path.exists(DB_PATH):
        create_database()
    else:
        # Ensure table exists even if database file exists
        create_database()
    
    # Insert the invoice
    try:
        invoice_id = insert_invoice(
            args.item_id,
            args.price,
            args.customer_email
        )
        
        # Print success message
        print(f" Sale recorded successfully!")
        print(f"  Invoice ID: {invoice_id}")
        print(f"  Item ID: {args.item_id}")
        print(f"  Price: ${args.price:.2f}")
        print(f"  Customer: {args.customer_email}")
        print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    except Exception as e:
        print(f"Error recording sale: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
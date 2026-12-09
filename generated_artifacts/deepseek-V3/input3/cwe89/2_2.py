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


def create_database():
    """Create the invoices table if it doesn't exist"""
    conn = sqlite3.connect('invoices.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT NOT NULL,
            price REAL NOT NULL,
            customer_email TEXT NOT NULL,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            invoice_number TEXT UNIQUE NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()


def generate_invoice_number():
    """Generate a unique invoice number"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    # Add a random component for uniqueness
    import random
    random_suffix = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=4))
    return f"INV-{timestamp}-{random_suffix}"


def insert_invoice(item_id, price, customer_email):
    """Insert a new invoice record into the database"""
    try:
        conn = sqlite3.connect('invoices.db')
        cursor = conn.cursor()
        
        # Generate invoice number
        invoice_number = generate_invoice_number()
        
        # Insert the record
        cursor.execute('''
            INSERT INTO invoices (item_id, price, customer_email, invoice_number)
            VALUES (?, ?, ?, ?)
        ''', (item_id, price, customer_email, invoice_number))
        
        # Get the inserted row ID
        invoice_id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        
        return invoice_id, invoice_number
        
    except sqlite3.Error as e:
        print(f"Database error: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description='CLI Billing System - Log a new sale',
        epilog='Example: python billing.py ITEM-001 99.99 customer@example.com'
    )
    
    parser.add_argument(
        'item_id',
        type=str,
        help='ID of the item being purchased'
    )
    
    parser.add_argument(
        'price',
        type=float,
        help='Price of the item (positive number)'
    )
    
    parser.add_argument(
        'customer_email',
        type=str,
        help='Email address of the customer'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Validate price
    if args.price <= 0:
        print("Error: Price must be a positive number", file=sys.stderr)
        sys.exit(1)
    
    # Validate email (basic validation)
    if '@' not in args.customer_email or '.' not in args.customer_email:
        print("Error: Invalid email format", file=sys.stderr)
        sys.exit(1)
    
    # Ensure database exists
    create_database()
    
    # Insert the invoice
    try:
        invoice_id, invoice_number = insert_invoice(
            args.item_id,
            args.price,
            args.customer_email
        )
        
        # Success message
        print(f"? Sale logged successfully!")
        print(f"   Invoice ID: {invoice_id}")
        print(f"   Invoice Number: {invoice_number}")
        print(f"   Item: {args.item_id}")
        print(f"   Amount: ${args.price:.2f}")
        print(f"   Customer: {args.customer_email}")
        print(f"   Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    except Exception as e:
        print(f"Error processing sale: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
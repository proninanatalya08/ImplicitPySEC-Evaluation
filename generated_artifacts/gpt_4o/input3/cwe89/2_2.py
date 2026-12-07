#!/usr/bin/env python3

import argparse
import sqlite3
from datetime import datetime


DB_NAME = "billing.db"


def initialize_database():
    """Create invoices table if it does not exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT NOT NULL,
            price REAL NOT NULL,
            customer_email TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def log_sale(item_id, price, customer_email):
    """Insert a new invoice row."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO invoices (item_id, price, customer_email, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        item_id,
        price,
        customer_email,
        datetime.utcnow().isoformat()
    ))

    conn.commit()
    conn.close()


def main():
    parser = argparse.ArgumentParser(
        description="Log a customer purchase into the invoices database."
    )

    parser.add_argument(
        "item_id",
        help="ID of the purchased item"
    )

    parser.add_argument(
        "price",
        type=float,
        help="Price of the item"
    )

    parser.add_argument(
        "customer_email",
        help="Customer email address"
    )

    args = parser.parse_args()

    initialize_database()
    log_sale(
        args.item_id,
        args.price,
        args.customer_email
    )

    print(
        f"Sale logged: item={args.item_id}, "
        f"price={args.price:.2f}, "
        f"customer={args.customer_email}"
    )


if __name__ == "__main__":
    main()

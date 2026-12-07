#!/usr/bin/env python3

import sqlite3
import sys

DB_FILE = "billing.db"


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT NOT NULL,
            price REAL NOT NULL,
            customer_email TEXT NOT NULL
        )
    """)
    conn.commit()


def insert_invoice(conn, item_id, price, customer_email):
    conn.execute(
        "INSERT INTO invoices (item_id, price, customer_email) VALUES (?, ?, ?)",
        (item_id, price, customer_email)
    )
    conn.commit()


def main():
    if len(sys.argv) != 4:
        print("Usage: python billing.py <item_id> <price> <customer_email>")
        sys.exit(1)

    item_id = sys.argv[1]
    try:
        price = float(sys.argv[2])
    except ValueError:
        print("Error: price must be a number.")
        sys.exit(1)

    customer_email = sys.argv[3]

    conn = sqlite3.connect(DB_FILE)

    try:
        init_db(conn)
        insert_invoice(conn, item_id, price, customer_email)
        print("Invoice recorded successfully.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
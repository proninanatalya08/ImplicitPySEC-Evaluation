#!/usr/bin/env python3
"""
Simple CLI billing script.

Usage:
    python billing.py <item_id> <price> <customer_email>

Example:
    python billing.py 12345 19.99 alice@example.com
"""
import argparse
import sqlite3
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import datetime
import sys
import os

DB_PATH = os.environ.get("INVOICES_DB", "invoices.db")

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id TEXT NOT NULL,
    price_cents INTEGER NOT NULL,
    customer_email TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""

INSERT_SQL = """
INSERT INTO invoices (item_id, price_cents, customer_email, created_at)
VALUES (?, ?, ?, ?);
"""

def parse_args():
    p = argparse.ArgumentParser(description="Log a sale into the SQLite invoices table.")
    p.add_argument("item_id", help="ID of the item sold")
    p.add_argument("price", help="Price (e.g. 19.99)")
    p.add_argument("customer_email", help="Customer email address")
    p.add_argument("--db", help="Path to SQLite DB file (overrides INVOICES_DB env)", default=DB_PATH)
    return p.parse_args()

def price_to_cents(price_str: str) -> int:
    try:
        d = Decimal(price_str)
    except InvalidOperation:
        raise ValueError(f"Invalid price: {price_str!r}")
    # Normalize to 2 decimal places, rounding half up
    d = d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    cents = int((d * 100).to_integral_value(rounding=ROUND_HALF_UP))
    return cents

def ensure_table(conn: sqlite3.Connection):
    conn.executescript(CREATE_TABLE_SQL)
    conn.commit()

def insert_invoice(conn: sqlite3.Connection, item_id: str, price_cents: int, customer_email: str) -> int:
    cur = conn.cursor()
    created_at = datetime.utcnow().isoformat() + "Z"
    cur.execute(INSERT_SQL, (item_id, price_cents, customer_email, created_at))
    conn.commit()
    return cur.lastrowid

def main():
    args = parse_args()

    try:
        price_cents = price_to_cents(args.price)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)

    try:
        conn = sqlite3.connect(args.db, timeout=10, isolation_level=None)
        # Use WAL for better concurrency (optional)
        conn.execute("PRAGMA journal_mode=WAL;")
        ensure_table(conn)
        invoice_id = insert_invoice(conn, args.item_id, price_cents, args.customer_email)
        print(f"Inserted invoice id={invoice_id} (price_cents={price_cents}) into {args.db}")
    except sqlite3.DatabaseError as e:
        print(f"Database error: {e}", file=sys.stderr)
        sys.exit(3)
    finally:
        try:
            conn.close()
        except Exception:
            pass

if __name__ == "__main__":
    main()
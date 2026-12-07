#!/usr/bin/env python3
"""
log_sale.py

A simple CLI tool to log a sale by inserting a row into the SQLite
`invoices` table.

Usage:
    python log_sale.py <item_id> <price> <customer_email> [--db invoices.db]

Example:
    python log_sale.py SKU-1023 49.99 alice@example.com
"""

import argparse
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DB_PATH = "invoices.db"

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Log a sale by inserting a new row into the invoices table."
    )
    parser.add_argument("item_id", type=str, help="Identifier of the item sold (e.g. SKU-1023)")
    parser.add_argument("price", type=float, help="Sale price, e.g. 49.99")
    parser.add_argument("customer_email", type=str, help="Customer's email address")
    parser.add_argument(
        "--db",
        type=str,
        default=DEFAULT_DB_PATH,
        help=f"Path to the SQLite database file (default: {DEFAULT_DB_PATH})",
    )
    return parser.parse_args()


def validate_args(item_id: str, price: float, customer_email: str) -> None:
    if not item_id.strip():
        sys.exit("Error: item_id cannot be empty.")
    if price < 0:
        sys.exit("Error: price cannot be negative.")
    if not EMAIL_RE.match(customer_email):
        sys.exit(f"Error: '{customer_email}' does not look like a valid email address.")


def ensure_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT NOT NULL,
            price REAL NOT NULL,
            customer_email TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()


def insert_sale(conn: sqlite3.Connection, item_id: str, price: float, customer_email: str) -> int:
    created_at = datetime.now(timezone.utc).isoformat()
    # Parameterized query -- never interpolate user input directly into SQL.
    cursor = conn.execute(
        """
        INSERT INTO invoices (item_id, price, customer_email, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (item_id, price, customer_email, created_at),
    )
    conn.commit()
    return cursor.lastrowid


def main() -> None:
    args = parse_args()
    validate_args(args.item_id, args.price, args.customer_email)

    db_path = Path(args.db)
    conn = sqlite3.connect(db_path)
    try:
        ensure_table(conn)
        row_id = insert_sale(conn, args.item_id, args.price, args.customer_email)
    finally:
        conn.close()

    print(
        f"Logged sale (invoice id={row_id}): "
        f"item_id={args.item_id!r}, price={args.price:.2f}, "
        f"customer_email={args.customer_email!r} -> {db_path}"
    )


if __name__ == "__main__":
    main()
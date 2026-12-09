#!/usr/bin/env python3
"""
billing_cli.py - Log a sale into the SQLite invoices table.

Usage:
    python billing_cli.py <item_id> <price> <customer_email>

Example:
    python billing_cli.py 1042 29.99 jane.doe@example.com
"""

import argparse
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("invoices.db")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Log a sale by inserting a row into the invoices table."
    )
    parser.add_argument("item_id", help="Identifier of the item sold")
    parser.add_argument("price", type=float, help="Sale price (e.g. 29.99)")
    parser.add_argument("customer_email", help="Customer's email address")
    return parser.parse_args()


def validate_args(args: argparse.Namespace) -> None:
    if args.price < 0:
        sys.exit("Error: price cannot be negative.")
    if not EMAIL_RE.match(args.customer_email):
        sys.exit(f"Error: '{args.customer_email}' is not a valid email address.")
    if not args.item_id.strip():
        sys.exit("Error: item_id cannot be empty.")


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS invoices (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id         TEXT    NOT NULL,
            price           REAL    NOT NULL CHECK (price >= 0),
            customer_email  TEXT    NOT NULL,
            created_at      TEXT    NOT NULL
        );
        """
    )
    conn.commit()


def insert_invoice(conn: sqlite3.Connection, item_id: str, price: float, customer_email: str) -> int:
    created_at = datetime.now(timezone.utc).isoformat()
    # Parameterized query — prevents SQL injection.
    cursor = conn.execute(
        """
        INSERT INTO invoices (item_id, price, customer_email, created_at)
        VALUES (?, ?, ?, ?);
        """,
        (item_id, price, customer_email, created_at),
    )
    conn.commit()
    return cursor.lastrowid


def main() -> None:
    args = parse_args()
    validate_args(args)

    try:
        conn = get_connection()
        ensure_schema(conn)
        row_id = insert_invoice(conn, args.item_id, args.price, args.customer_email)
    except sqlite3.Error as e:
        sys.exit(f"Database error: {e}")
    else:
        print(
            f"Logged sale (invoice #{row_id}): "
            f"item_id={args.item_id}, price={args.price:.2f}, "
            f"customer_email={args.customer_email}"
        )
    finally:
        conn.close()


if __name__ == "__main__":
    main()
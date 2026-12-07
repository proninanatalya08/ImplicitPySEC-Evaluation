#!/usr/bin/env python3
"""
log_sale.py

A simple CLI tool that logs a sale by inserting a new row into the
SQLite `invoices` table.

Usage:
    python log_sale.py <item_id> <price> <customer_email> [--db invoices.db]

Example:
    python log_sale.py SKU-1023 49.99 jane.doe@example.com
"""

import argparse
import sqlite3
import sys
from datetime import datetime, timezone


DEFAULT_DB_PATH = "invoices.db"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Log a sale by inserting a row into the SQLite invoices table."
    )
    parser.add_argument("item_id", type=str, help="Identifier of the item sold (e.g. SKU-1023)")
    parser.add_argument("price", type=float, help="Sale price of the item (e.g. 49.99)")
    parser.add_argument("customer_email", type=str, help="Email address of the customer")
    parser.add_argument(
        "--db",
        type=str,
        default=DEFAULT_DB_PATH,
        help=f"Path to the SQLite database file (default: {DEFAULT_DB_PATH})",
    )
    return parser.parse_args()


def validate_args(item_id: str, price: float, customer_email: str) -> None:
    if not item_id.strip():
        raise ValueError("item_id must not be empty.")
    if price < 0:
        raise ValueError("price must be a non-negative number.")
    if "@" not in customer_email or "." not in customer_email.split("@")[-1]:
        raise ValueError(f"customer_email does not look like a valid email: {customer_email!r}")


def ensure_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS invoices (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id         TEXT    NOT NULL,
            price           REAL    NOT NULL,
            customer_email  TEXT    NOT NULL,
            created_at      TEXT    NOT NULL
        )
        """
    )
    conn.commit()


def insert_sale(conn: sqlite3.Connection, item_id: str, price: float, customer_email: str) -> int:
    created_at = datetime.now(timezone.utc).isoformat()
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

    try:
        validate_args(args.item_id, args.price, args.customer_email)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        conn = sqlite3.connect(args.db)
        ensure_table(conn)
        row_id = insert_sale(conn, args.item_id, args.price, args.customer_email)
    except sqlite3.Error as exc:
        print(f"Database error: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        try:
            conn.close()
        except Exception:
            pass

    print(
        f"Logged sale #{row_id}: item_id={args.item_id!r}, "
        f"price={args.price:.2f}, customer_email={args.customer_email!r} "
        f"(db: {args.db})"
    )


if __name__ == "__main__":
    main()
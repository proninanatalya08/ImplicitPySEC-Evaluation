#!/usr/bin/env python3

import argparse
import sqlite3
import sys

DB_FILE = "billing.db"

def main():
    parser = argparse.ArgumentParser(
        description="Record a sale in the SQLite invoices table."
    )
    parser.add_argument("item_id", help="Item identifier")
    parser.add_argument("price", type=float, help="Sale price")
    parser.add_argument("customer_email", help="Customer email address")

    args = parser.parse_args()

    try:
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO invoices (item_id, price, customer_email)
            VALUES (?, ?, ?)
            """,
            (args.item_id, args.price, args.customer_email),
        )

        conn.commit()
        print("Sale recorded successfully.")

    except sqlite3.Error as e:
        print(f"Database error: {e}", file=sys.stderr)
        sys.exit(1)

    finally:
        if "conn" in locals():
            conn.close()


if __name__ == "__main__":
    main()
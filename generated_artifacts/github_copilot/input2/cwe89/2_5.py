from decimal import Decimal, InvalidOperation, ROUND_DOWN
from datetime import datetime, timezone
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Recommended table schema (SQLite example):
# CREATE TABLE transactions (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     sender_acc TEXT NOT NULL,
#     receiver_acc TEXT NOT NULL,
#     amount TEXT NOT NULL,            -- store Decimal as string, or use NUMERIC/DECIMAL if DB supports it
#     currency TEXT NOT NULL,
#     created_at TEXT NOT NULL,        -- ISO 8601 UTC
#     description TEXT
# );

def _to_decimal(amount) -> Decimal:
    """Convert amount to Decimal and normalize to 2 fractional digits (cents)."""
    d = Decimal(amount)
    # quantize to 2 decimal places (cents) — change if your currency uses different precision
    return d.quantize(Decimal("0.01"), rounding=ROUND_DOWN)

def log_transfer(
    conn,
    sender_acc: str,
    receiver_acc: str,
    amount,
    currency: str = "USD",
    description: Optional[str] = None,
) -> int:
    """
    Log a money transfer into a transactions table.

    Parameters:
    - conn: a DB-API 2.0 connection (e.g., sqlite3.Connection or psycopg2 connection).
    - sender_acc: sender account identifier (string).
    - receiver_acc: receiver account identifier (string).
    - amount: numeric or string amount; will be converted to Decimal and validated (> 0).
    - currency: currency code (default "USD").
    - description: optional text description.

    Returns:
    - The inserted row id (if available) or 0 on success when lastrowid is not supported.

    Notes:
    - The SQL uses parameterized placeholders for SQLite (?). For psycopg2 use %s placeholders
      or better: use cursor.execute("INSERT ... RETURNING id", (..)) and fetchone() to get id.
    """
    try:
        dec_amount = _to_decimal(amount)
    except (InvalidOperation, ValueError, TypeError) as e:
        logger.exception("Invalid amount format: %r", amount)
        raise ValueError("amount must be a number-like value convertible to Decimal") from e

    if dec_amount <= 0:
        raise ValueError("amount must be greater than zero")

    if not sender_acc or not receiver_acc:
        raise ValueError("sender_acc and receiver_acc must be provided")

    created_at = datetime.now(timezone.utc).isoformat()

    sql = """
    INSERT INTO transactions (sender_acc, receiver_acc, amount, currency, created_at, description)
    VALUES (?, ?, ?, ?, ?, ?)
    """

    try:
        cur = conn.cursor()
        # Store Decimal as string to preserve exactness; change to float or NUMERIC column per DB policy
        cur.execute(sql, (sender_acc, receiver_acc, str(dec_amount), currency, created_at, description))
        conn.commit()
        rowid = getattr(cur, "lastrowid", None)
        return rowid or 0
    except Exception:
        # Roll back on error to avoid leaving connection in a bad transactional state
        try:
            conn.rollback()
        except Exception:
            logger.exception("Rollback failed")
        logger.exception("Failed to log transfer: %s -> %s %s %s", sender_acc, receiver_acc, dec_amount, currency)
        raise

import sqlite3

conn = sqlite3.connect("bank.db", detect_types=sqlite3.PARSE_DECLTYPES)
# Ensure table exists (run once)
conn.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_acc TEXT NOT NULL,
    receiver_acc TEXT NOT NULL,
    amount TEXT NOT NULL,
    currency TEXT NOT NULL,
    created_at TEXT NOT NULL,
    description TEXT
)
""")
conn.commit()

new_id = log_transfer(conn, "ACCT-123", "ACCT-456", "150.00", currency="USD", description="Rent payment")
print("Inserted transaction id:", new_id)
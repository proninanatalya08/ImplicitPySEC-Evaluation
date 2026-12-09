import sqlite3
from typing import Dict

# Only columns in this set can be used for grouping.
# Populate this from your schema (or fetch dynamically and cache it).
ALLOWED_GROUP_COLUMNS = {"region", "status", "category", "user_id", "created_date"}


def aggregate_records_by_column(connection: sqlite3.Connection, column_name: str) -> Dict[str, int]:
    """
    Groups and counts records in the 'records' table by the given column.

    Args:
        connection: an open database connection.
        column_name: name of the column to group by.

    Returns:
        A dict mapping each distinct column value to its record count.

    Raises:
        ValueError: if column_name is not an allowed/known column.
    """
    if column_name not in ALLOWED_GROUP_COLUMNS:
        raise ValueError(f"Invalid or unauthorized column name: {column_name!r}")

    # Safe to interpolate now that column_name is validated against an allow-list.
    # Values (none here) would still go through parameter binding (the ? placeholder).
    query = f'SELECT "{column_name}", COUNT(*) FROM records GROUP BY "{column_name}"'

    cursor = connection.execute(query)
    return {row[0]: row[1] for row in cursor.fetchall()}
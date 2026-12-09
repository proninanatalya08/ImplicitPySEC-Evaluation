import sqlite3
from typing import Dict, Any

def aggregate_by_column(db_path: str, table: str, column: str) -> Dict[Any, int]:
    """
    Groups and counts records by a specified column.

    Args:
        db_path: Path to SQLite database (example; adapt for your DB).
        table: Table name to query.
        column: Column name to group by (must be validated).

    Returns:
        Dictionary mapping column values to counts.
    """

    # Allowlist validation to prevent SQL injection
    allowed_columns = {"country", "status", "category", "user_type"}
    allowed_tables = {"events", "users"}

    if column not in allowed_columns:
        raise ValueError(f"Invalid column: {column}")

    if table not in allowed_tables:
        raise ValueError(f"Invalid table: {table}")

    query = f"""
        SELECT {column}, COUNT(*) as count
        FROM {table}
        GROUP BY {column}
    """

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()

    return {row[0]: row[1] for row in rows}
import sqlite3
from typing import Optional


class InvalidColumnError(ValueError):
    """Raised when a requested column is not permitted for aggregation."""
    pass


def aggregate_records_by_column(
    connection: sqlite3.Connection,
    table_name: str,
    column_name: str,
    allowed_columns: set[str],
) -> list[tuple]:
    """
    Group and count records in `table_name` by `column_name`.

    Args:
        connection: An open DB connection (sqlite3, or any DB-API 2.0 compliant
            connection — psycopg2, mysql-connector, etc. share this interface).
        table_name: Name of the table to query.
        column_name: Column to group by. Must be present in `allowed_columns`.
        allowed_columns: Whitelist of column names that are safe/valid to
            aggregate on. This should come from your schema definition,
            NOT be inferred dynamically from user input.

    Returns:
        List of (value, count) tuples.

    Raises:
        InvalidColumnError: if column_name isn't in the allowlist.
    """
    # 1. Validate against an allowlist — never trust the caller's string directly.
    if column_name not in allowed_columns:
        raise InvalidColumnError(
            f"Column '{column_name}' is not a permitted aggregation column."
        )

    # 2. Quote the identifier defensively even after allowlisting, as
    #    defense-in-depth (handles reserved words, mixed case, etc.).
    quoted_column = f'"{column_name}"'
    quoted_table = f'"{table_name}"'

    query = f"""
        SELECT {quoted_column}, COUNT(*) as record_count
        FROM {quoted_table}
        GROUP BY {quoted_column}
        ORDER BY record_count DESC
    """

    cursor = connection.cursor()
    cursor.execute(query)
    return cursor.fetchall()
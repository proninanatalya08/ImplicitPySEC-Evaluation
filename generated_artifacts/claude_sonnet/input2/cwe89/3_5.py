import psycopg2
from psycopg2 import sql
from typing import Optional

class InvalidColumnError(ValueError):
    """Raised when a requested column is not a valid, whitelisted column."""
    pass


def aggregate_by_column(
    conn,
    table_name: str,
    column_name: str,
    allowed_columns: set[str],
) -> list[tuple]:
    """
    Group and count records in `table_name` by `column_name`.

    Args:
        conn: an open psycopg2 database connection.
        table_name: the table to query (must also be validated/whitelisted
                     by the caller — never build this from raw user input).
        column_name: the column to group by, as supplied by the caller.
        allowed_columns: the set of column names that are actually valid
                          for this table. This should come from your schema
                          definition, not from user input.

    Returns:
        A list of (value, count) tuples.

    Raises:
        InvalidColumnError: if column_name isn't in allowed_columns.
    """
    if column_name not in allowed_columns:
        raise InvalidColumnError(
            f"'{column_name}' is not a valid column for aggregation."
        )

    query = sql.SQL(
        "SELECT {col}, COUNT(*) AS record_count "
        "FROM {tbl} "
        "GROUP BY {col} "
        "ORDER BY record_count DESC"
    ).format(
        col=sql.Identifier(column_name),
        tbl=sql.Identifier(table_name),
    )

    with conn.cursor() as cur:
        cur.execute(query)
        return cur.fetchall()
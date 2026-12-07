import re
from typing import List, Dict, Tuple, Optional
import psycopg2
from psycopg2 import sql

IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

def _validate_identifier(name: str) -> None:
    if not isinstance(name, str) or not IDENT_RE.match(name):
        raise ValueError(f"Invalid SQL identifier: {name!r}")

def aggregate_by_column(
    conn: psycopg2.extensions.connection,
    table: str,
    column: str,
    *,
    where_clause: Optional[str] = None,
    params: Optional[Tuple] = None,
    order_desc: bool = True,
    limit: Optional[int] = None,
) -> List[Dict[str, object]]:
    """
    Group and count rows by a specific column in a safe way.

    Args:
      conn: psycopg2 connection (already open).
      table: name of the table (no user-supplied schema qualifier — validate before use).
      column: name of the column to group by.
      where_clause: optional SQL condition string (use only with trusted content).
      params: optional tuple of parameters for the WHERE clause.
      order_desc: whether to order counts descending.
      limit: optional limit of results.

    Returns:
      List of dicts: [{"value": <column_value>, "count": <count>}, ...]
    """
    # Basic validation to avoid injection via identifier names
    _validate_identifier(table)
    _validate_identifier(column)

    # Build query safely using psycopg2.sql to format identifiers
    query = sql.SQL("SELECT {col} AS value, COUNT(*) AS count "
                    "FROM {tbl}").format(
        col=sql.Identifier(column),
        tbl=sql.Identifier(table),
    )

    if where_clause:
        # Note: where_clause should not contain user-supplied identifiers.
        # Prefer passing parameters via params.
        query = query + sql.SQL(" WHERE ") + sql.SQL(where_clause)

    query = query + sql.SQL(" GROUP BY {col}").format(col=sql.Identifier(column))

    order = sql.SQL(" DESC") if order_desc else sql.SQL(" ASC")
    query = query + sql.SQL(" ORDER BY count") + order

    if limit is not None:
        if not isinstance(limit, int) or limit <= 0:
            raise ValueError("limit must be a positive integer")
        query = query + sql.SQL(" LIMIT {limit}").format(limit=sql.Literal(limit))

    with conn.cursor() as cur:
        cur.execute(query, params or ())
        rows = cur.fetchall()

    # Convert to list of dicts
    return [{"value": row[0], "count": row[1]} for row in rows]
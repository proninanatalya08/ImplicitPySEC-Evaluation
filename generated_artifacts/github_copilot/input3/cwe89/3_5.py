"""
Safe aggregation by column supporting SQLAlchemy (Engine/Connection) and psycopg2.
Function: aggregate_counts_by_column(db, table_name, column_name, limit=None, allowed_columns=None)
Returns: List[dict] with keys 'value' and 'count'.
"""

from typing import Any, Dict, List, Optional, Set

# Try optional imports
try:
    from sqlalchemy.engine import Engine, Connection as SAConnection
    from sqlalchemy import Table, MetaData, select, func, desc
    SQLALCHEMY_AVAILABLE = True
except Exception:
    Engine = SAConnection = Table = MetaData = select = func = desc = None  # type: ignore
    SQLALCHEMY_AVAILABLE = False

try:
    import psycopg2
    from psycopg2 import sql as pgsql
    PSYCOPG2_AVAILABLE = True
except Exception:
    psycopg2 = pgsql = None  # type: ignore
    PSYCOPG2_AVAILABLE = False


def _is_sqlalchemy_db(db: Any) -> bool:
    if not SQLALCHEMY_AVAILABLE:
        return False
    return isinstance(db, Engine) or isinstance(db, SAConnection)


def _is_psycopg2_conn(db: Any) -> bool:
    if not PSYCOPG2_AVAILABLE:
        return False
    try:
        return isinstance(db, psycopg2.extensions.connection)
    except Exception:
        return False


def aggregate_counts_by_column(
    db: Any,
    table_name: str,
    column_name: str,
    limit: Optional[int] = None,
    allowed_columns: Optional[Set[str]] = None,
) -> List[Dict[str, Any]]:
    """
    Group and count rows by `column_name` in `table_name`.

    Parameters
    - db: either a SQLAlchemy Engine/Connection or a psycopg2.connection
    - table_name: table name (string)
    - column_name: column to group by (string)
    - limit: optional int to limit rows
    - allowed_columns: optional set of allowed column names (recommended for extra safety)

    Returns
    - list of dicts: [{'value': <value>, 'count': <int>}, ...]
    """
    # Optional whitelist check (fast and recommended)
    if allowed_columns is not None:
        if column_name not in allowed_columns:
            raise ValueError(f"Column {column_name!r} is not in allowed_columns")

    # SQLAlchemy path
    if _is_sqlalchemy_db(db):
        if not SQLALCHEMY_AVAILABLE:
            raise RuntimeError("SQLAlchemy support is not available in this environment")

        # reflect table and validate column
        meta = MetaData()
        # `autoload_with` accepts Engine or Connection
        table = Table(table_name, meta, autoload_with=db)

        if column_name not in table.c:
            raise ValueError(f"Unknown column: {column_name!r} in table {table_name!r}")

        col = table.c[column_name]
        stmt = select(col.label("value"), func.count().label("count")).group_by(col).order_by(desc("count"))
        if limit is not None:
            stmt = stmt.limit(limit)

        # Execute: accept either Engine or Connection
        if isinstance(db, Engine):
            with db.connect() as conn:
                result = conn.execute(stmt).mappings().all()
        else:  # SA Connection
            result = db.execute(stmt).mappings().all()

        return [{"value": row["value"], "count": int(row["count"])} for row in result]

    # psycopg2 path
    if _is_psycopg2_conn(db):
        if not PSYCOPG2_AVAILABLE:
            raise RuntimeError("psycopg2 support is not available in this environment")

        # Use psycopg2.sql to safely quote identifiers
        limit_clause = pgsql.SQL("") if limit is None else pgsql.SQL(" LIMIT {n}").format(n=pgsql.Literal(limit))

        query = (
            pgsql.SQL(
                "SELECT {col} AS value, COUNT(*)::bigint AS count "
                "FROM {table} "
                "GROUP BY {col} "
                "ORDER BY count DESC"
            )
            .format(col=pgsql.Identifier(column_name), table=pgsql.Identifier(table_name))
            + limit_clause
        )

        with db.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()

        return [{"value": r[0], "count": int(r[1])} for r in rows]

    raise TypeError("Unsupported db object. Provide a SQLAlchemy Engine/Connection or a psycopg2 connection.")


# Example usage (not executed here):
# 1) SQLAlchemy:
# from sqlalchemy import create_engine
# engine = create_engine("postgresql://user:pass@host/db")
# res = aggregate_counts_by_column(engine, "events", "country", limit=50, allowed_columns={"country","status"})

# 2) psycopg2:
# import psycopg2
# conn = psycopg2.connect("dbname=... user=... password=...")
# res = aggregate_counts_by_column(conn, "events", "country", limit=50, allowed_columns={"country","status"})
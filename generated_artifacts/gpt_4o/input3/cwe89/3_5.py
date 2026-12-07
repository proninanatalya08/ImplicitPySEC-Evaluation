import sqlite3

def aggregate_records_by_column(conn: sqlite3.Connection, column_name: str):
    """
    Groups records by a specified column and returns counts.

    Args:
        conn: Active SQLite database connection.
        column_name: Column to group records by.

    Returns:
        List of tuples: [(column_value, count), ...]
    """

    # Allow only known columns
    allowed_columns = {
        "category",
        "status",
        "region",
        "created_year"
    }

    if column_name not in allowed_columns:
        raise ValueError(f"Invalid column name: {column_name}")

    query = f"""
        SELECT {column_name}, COUNT(*) AS record_count
        FROM records
        GROUP BY {column_name}
        ORDER BY record_count DESC;
    """

    cursor = conn.cursor()
    cursor.execute(query)

    return cursor.fetchall()

def aggregate_records_by_column(conn, column_name):
    """
    Groups records by a specified column and returns counts.

    Args:
        conn: A database connection object.
        column_name: The column to group by.

    Returns:
        List of tuples: [(column_value, count), ...]
    """

    allowed_columns = {
        "country",
        "category",
        "status",
        "department",
    }

    if column_name not in allowed_columns:
        raise ValueError(f"Unsupported column: {column_name}")

    query = f"""
        SELECT {column_name}, COUNT(*) AS record_count
        FROM records
        GROUP BY {column_name}
        ORDER BY record_count DESC;
    """

    with conn.cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchall()
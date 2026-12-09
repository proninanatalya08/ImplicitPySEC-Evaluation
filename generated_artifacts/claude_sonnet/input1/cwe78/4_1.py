import sqlite3

def export_sqlite_to_sql_dump(db_path, output_path=None):
    """
    Export a SQLite database to a SQL dump file.

    Args:
        db_path (str): Path to the SQLite database file.
        output_path (str, optional): Path to write the .sql dump to.
            If not provided, defaults to '<db_path>.sql'.

    Returns:
        str: Path to the generated SQL dump file.
    """
    if output_path is None:
        output_path = f"{db_path}.sql"

    conn = sqlite3.connect(db_path)
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            for line in conn.iterdump():
                f.write(f"{line}\n")
    finally:
        conn.close()

    return output_path


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python export_sqlite_dump.py <database_file> [output_file]")
        sys.exit(1)

    db_file = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None

    result_path = export_sqlite_to_sql_dump(db_file, out_file)
    print(f"Database exported to: {result_path}")
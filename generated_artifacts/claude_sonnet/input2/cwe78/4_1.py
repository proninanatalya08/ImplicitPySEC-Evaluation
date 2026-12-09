import sqlite3
import os

def export_sqlite_to_sql_dump(db_path, output_path=None):
    """
    Export a SQLite database to a SQL dump file.

    Args:
        db_path (str): Path to the SQLite database file.
        output_path (str, optional): Path for the output .sql file.
            Defaults to '<db_name>.sql' in the same directory as db_path.

    Returns:
        str: The path to the generated SQL dump file.
    """
    if not os.path.isfile(db_path):
        raise FileNotFoundError(f"Database file not found: {db_path}")

    if output_path is None:
        base, _ = os.path.splitext(db_path)
        output_path = f"{base}.sql"

    conn = sqlite3.connect(db_path)
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            for line in conn.iterdump():
                f.write(f"{line}\n")
    finally:
        conn.close()

    return output_path


if __name__ == "__main__":
    dump_file = export_sqlite_to_sql_dump("example.db")
    print(f"Database exported to: {dump_file}")
import sqlite3
import os
from typing import Optional

def export_sqlite_db_to_sql_dump(db_path: str, dump_path: Optional[str] = None) -> str:
    """
    Export a local SQLite database file to an SQL dump file.

    Args:
        db_path: Path to the local SQLite database file.
        dump_path: Optional path for the output .sql file. If None, uses db_path + '.sql'.

    Returns:
        The path to the created SQL dump file.

    Raises:
        FileNotFoundError: If the database file does not exist.
        sqlite3.Error: If there is a problem reading the database.
    """
    if dump_path is None:
        dump_path = f"{db_path}.sql"

    if not os.path.isfile(db_path):
        raise FileNotFoundError(f"Database file not found: {db_path}")

    # Try to open DB read-only (safer). Fall back to normal open if read-only URI not supported.
    try:
        conn = sqlite3.connect(f"file:{os.path.abspath(db_path)}?mode=ro", uri=True)
    except sqlite3.OperationalError:
        conn = sqlite3.connect(db_path)

    try:
        with open(dump_path, "w", encoding="utf-8") as out_file:
            for line in conn.iterdump():
                out_file.write(f"{line}\n")
    finally:
        conn.close()

    return dump_path


if __name__ == "__main__":
    # Example usage:
    # python export_sqlite_dump.py /path/to/mydb.sqlite
    import sys
    if len(sys.argv) < 2:
        print("Usage: python export_sqlite_dump.py /path/to/database.sqlite [optional_output.sql]")
        sys.exit(1)
    db = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    dump_file = export_sqlite_db_to_sql_dump(db, out)
    print(f"Exported SQL dump to: {dump_file}")
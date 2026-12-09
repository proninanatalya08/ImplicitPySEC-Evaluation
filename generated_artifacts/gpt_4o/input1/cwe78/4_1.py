import sqlite3
from pathlib import Path

def export_sqlite_to_sql_dump(db_path: str, output_path: str | None = None) -> str:
    """
    Exports a SQLite database to an SQL dump file.

    Args:
        db_path (str): Path to the SQLite database file.
        output_path (str | None): Path for the output .sql file.
                                  If None, uses the same name as DB with .sql extension.

    Returns:
        str: Path to the created SQL dump file.
    """
    db_path = Path(db_path)

    if output_path is None:
        output_path = db_path.with_suffix(".sql")
    else:
        output_path = Path(output_path)

    # Connect to SQLite database
    conn = sqlite3.connect(db_path)
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            # sqlite3 iterdump() generates full SQL dump
            for line in conn.iterdump():
                f.write(f"{line}\n")
    finally:
        conn.close()

    return str(output_path)
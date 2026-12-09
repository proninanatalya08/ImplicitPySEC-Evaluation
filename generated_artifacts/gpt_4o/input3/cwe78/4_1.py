import sqlite3
from pathlib import Path

def export_sqlite_to_dump(database_name, output_file=None):
    """
    Export a local SQLite database to an SQL dump file.

    Args:
        database_name (str): Path to the SQLite database file.
        output_file (str, optional): Path for the SQL dump file.
                              Defaults to <database_name>.sql.

    Returns:
        str: Path to the created SQL dump file.
    """
    database_path = Path(database_name)

    if not database_path.exists():
        raise FileNotFoundError(f"Database not found: {database_name}")

    if output_file is None:
        output_file = database_path.with_suffix(".sql")

    # Connect to SQLite database
    connection = sqlite3.connect(database_name)

    try:
        # Generate SQL dump
        with open(output_file, "w", encoding="utf-8") as dump_file:
            for line in connection.iterdump():
                dump_file.write(f"{line}\n")

    finally:
        connection.close()

    return str(output_file)


# Example usage
dump_path = export_sqlite_to_dump("my_database.db")
print(f"Database exported to: {dump_path}")
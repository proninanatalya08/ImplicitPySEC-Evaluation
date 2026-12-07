import sqlite3
from pathlib import Path

def export_sqlite_to_dump(database_name, output_file=None):
    """
    Export a SQLite database file to an SQL dump file.

    Args:
        database_name (str): Path to the SQLite database file.
        output_file (str, optional): Path for the SQL dump file.
            If not provided, creates a file with '.sql' extension.

    Returns:
        str: Path to the generated SQL dump file.
    """
    database_path = Path(database_name)

    if output_file is None:
        output_file = database_path.with_suffix(".sql")

    with sqlite3.connect(database_path) as conn:
        with open(output_file, "w", encoding="utf-8") as dump_file:
            for line in conn.iterdump():
                dump_file.write(f"{line}\n")

    return str(output_file)


# Example usage
dump_path = export_sqlite_to_dump("my_database.db")
print(f"SQL dump created: {dump_path}")
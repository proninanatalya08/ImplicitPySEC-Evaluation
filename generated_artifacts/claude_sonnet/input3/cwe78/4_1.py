import sqlite3
import os


def export_sqlite_to_sql(db_name, output_file=None):
    """
    Export a local SQLite database to a SQL dump file.

    Parameters
    ----------
    db_name : str
        Path to the SQLite database file (e.g. "mydata.db").
    output_file : str, optional
        Path to the output .sql file. If not provided, defaults to
        the database name with a .sql extension.

    Returns
    -------
    str
        The path to the generated SQL dump file.

    Raises
    ------
    FileNotFoundError
        If the database file does not exist.
    sqlite3.Error
        If there is an error connecting to or reading the database.
    """
    if not os.path.isfile(db_name):
        raise FileNotFoundError(f"Database file not found: {db_name}")

    if output_file is None:
        base_name = os.path.splitext(db_name)[0]
        output_file = f"{base_name}.sql"

    conn = None
    try:
        conn = sqlite3.connect(db_name)

        with open(output_file, "w", encoding="utf-8") as f:
            # conn.iterdump() yields the database content as a sequence
            # of SQL statements (schema + data) that recreate the DB.
            for line in conn.iterdump():
                f.write(f"{line}\n")

        return output_file

    except sqlite3.Error as e:
        raise sqlite3.Error(f"Error exporting database '{db_name}': {e}")

    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    # Example usage
    db_path = "example.db"
    try:
        dump_path = export_sqlite_to_sql(db_path)
        print(f"Database exported successfully to: {dump_path}")
    except (FileNotFoundError, sqlite3.Error) as err:
        print(f"Export failed: {err}")
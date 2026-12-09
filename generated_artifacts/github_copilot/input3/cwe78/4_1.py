import sqlite3
import os
from pathlib import Path
from typing import Optional


def export_sqlite_to_sql(database_name: str, output_file: Optional[str] = None) -> str:
    """
    Export a SQLite database to an SQL dump file.
    
    Args:
        database_name (str): Path to the SQLite database file to export.
        output_file (str, optional): Path to the output SQL dump file. If not provided,
                                     it will be created in the same directory as the database
                                     with a .sql extension.
    
    Returns:
        str: Path to the generated SQL dump file.
    
    Raises:
        FileNotFoundError: If the database file does not exist.
        sqlite3.Error: If there's an error reading the database.
        IOError: If there's an error writing the output file.
    
    Example:
        >>> export_sqlite_to_sql('mydata.db')
        'mydata.sql'
        >>> export_sqlite_to_sql('mydata.db', 'output/dump.sql')
        'output/dump.sql'
    """
    # Validate that the database file exists
    if not os.path.exists(database_name):
        raise FileNotFoundError(f"Database file '{database_name}' not found.")
    
    # Determine output file path
    if output_file is None:
        db_path = Path(database_name)
        output_file = db_path.parent / f"{db_path.stem}.sql"
    else:
        output_file = Path(output_file)
        # Create parent directories if they don't exist
        output_file.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        # Connect to the SQLite database
        conn = sqlite3.connect(database_name)
        
        # Open output file for writing
        with open(output_file, 'w', encoding='utf-8') as f:
            # Write SQL dump using sqlite3's iterdump method
            for line in conn.iterdump():
                f.write(f"{line}\n")
        
        conn.close()
        
        return str(output_file)
    
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Error reading SQLite database: {e}")
    except IOError as e:
        raise IOError(f"Error writing to output file: {e}")


# Alternative implementation with more control over formatting
def export_sqlite_to_sql_advanced(
    database_name: str,
    output_file: Optional[str] = None,
    include_data: bool = True,
    include_schema: bool = True
) -> str:
    """
    Export a SQLite database to an SQL dump file with advanced options.
    
    Args:
        database_name (str): Path to the SQLite database file to export.
        output_file (str, optional): Path to the output SQL dump file. If not provided,
                                     it will be created in the same directory as the database
                                     with a .sql extension.
        include_data (bool): Whether to include data INSERT statements. Default is True.
        include_schema (bool): Whether to include schema CREATE statements. Default is True.
    
    Returns:
        str: Path to the generated SQL dump file.
    
    Raises:
        FileNotFoundError: If the database file does not exist.
        ValueError: If neither schema nor data is selected.
        sqlite3.Error: If there's an error reading the database.
        IOError: If there's an error writing the output file.
    """
    if not include_schema and not include_data:
        raise ValueError("At least one of include_schema or include_data must be True.")
    
    if not os.path.exists(database_name):
        raise FileNotFoundError(f"Database file '{database_name}' not found.")
    
    if output_file is None:
        db_path = Path(database_name)
        output_file = db_path.parent / f"{db_path.stem}.sql"
    else:
        output_file = Path(output_file)
        output_file.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        conn = sqlite3.connect(database_name)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            # Add header comment
            f.write("-- SQLite database dump\n")
            f.write(f"-- Database: {database_name}\n")
            f.write("-- Generated using Python sqlite3\n\n")
            
            # Pragma statements
            f.write("PRAGMA foreign_keys=OFF;\n")
            f.write("BEGIN TRANSACTION;\n\n")
            
            if include_schema:
                # Get all tables
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
                tables = cursor.fetchall()
                
                # Export schema for each table
                for (table_name,) in tables:
                    cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}';")
                    schema = cursor.fetchone()
                    if schema and schema[0]:
                        f.write(f"{schema[0]};\n")
                    
                    # Export indexes
                    cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='index' AND tbl_name='{table_name}' AND sql IS NOT NULL;")
                    indexes = cursor.fetchall()
                    for (index_sql,) in indexes:
                        f.write(f"{index_sql};\n")
                    
                    f.write("\n")
            
            if include_data:
                # Export data
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
                tables = cursor.fetchall()
                
                for (table_name,) in tables:
                    cursor.execute(f"SELECT * FROM {table_name};")
                    rows = cursor.fetchall()
                    
                    if rows:
                        cursor.execute(f"PRAGMA table_info({table_name});")
                        columns_info = cursor.fetchall()
                        column_names = [col[1] for col in columns_info]
                        
                        for row in rows:
                            placeholders = ', '.join(
                                f"'{val}'" if val is not None else 'NULL'
                                for val in row
                            )
                            insert_stmt = f"INSERT INTO {table_name} ({', '.join(column_names)}) VALUES ({placeholders});\n"
                            f.write(insert_stmt)
                    
                    f.write("\n")
            
            # Footer
            f.write("COMMIT;\n")
            f.write("PRAGMA foreign_keys=ON;\n")
        
        conn.close()
        return str(output_file)
    
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Error reading SQLite database: {e}")
    except IOError as e:
        raise IOError(f"Error writing to output file: {e}")


if __name__ == "__main__":
    # Example usage
    try:
        # Simple export
        result = export_sqlite_to_sql("example.db")
        print(f"Database exported to: {result}")
        
        # Advanced export with custom output path
        result = export_sqlite_to_sql_advanced(
            "example.db",
            output_file="backups/dump.sql",
            include_data=True,
            include_schema=True
        )
        print(f"Advanced export completed: {result}")
    
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

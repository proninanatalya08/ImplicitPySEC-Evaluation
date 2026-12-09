import sqlite3
import os
from typing import Optional


def export_sqlite_to_sql_dump(
    db_name: str,
    output_file: Optional[str] = None,
    db_path: str = "."
) -> str:
    """
    Export data from a SQLite database to an SQL dump file.
    
    Args:
        db_name (str): Name of the SQLite database file (with or without .db extension)
        output_file (str, optional): Path for the output SQL dump file. 
                                    Defaults to '<db_name>.sql'
        db_path (str, optional): Directory containing the database file. Defaults to current directory
        
    Returns:
        str: Path to the created SQL dump file
        
    Raises:
        FileNotFoundError: If the database file is not found
        sqlite3.DatabaseError: If there's an error reading the database
        IOError: If there's an error writing the output file
        
    Example:
        >>> export_sqlite_to_sql_dump('mydb.db', 'backup.sql')
        'backup.sql'
    """
    
    # Normalize database name - add .db extension if not present
    if not db_name.endswith('.db'):
        db_path_full = os.path.join(db_path, f"{db_name}.db")
    else:
        db_path_full = os.path.join(db_path, db_name)
    
    # Check if database file exists
    if not os.path.exists(db_path_full):
        raise FileNotFoundError(f"Database file not found: {db_path_full}")
    
    # Set default output file name if not provided
    if output_file is None:
        db_name_base = db_name.replace('.db', '')
        output_file = f"{db_name_base}.sql"
    
    try:
        # Connect to the SQLite database
        connection = sqlite3.connect(db_path_full)
        
        # Open output file for writing
        with open(output_file, 'w', encoding='utf-8') as f:
            # Get the SQL dump using iterdump()
            for line in connection.iterdump():
                f.write(f"{line}\n")
        
        connection.close()
        
        print(f"Successfully exported database '{db_path_full}' to '{output_file}'")
        return output_file
        
    except sqlite3.DatabaseError as e:
        raise sqlite3.DatabaseError(f"Error reading database: {str(e)}")
    except IOError as e:
        raise IOError(f"Error writing to output file: {str(e)}")


def export_sqlite_to_sql_dump_advanced(
    db_name: str,
    output_file: Optional[str] = None,
    db_path: str = ".",
    include_tables: Optional[list] = None,
    exclude_tables: Optional[list] = None,
    include_data: bool = True
) -> str:
    """
    Advanced export function with filtering capabilities.
    
    Args:
        db_name (str): Name of the SQLite database file
        output_file (str, optional): Path for the output SQL dump file
        db_path (str, optional): Directory containing the database file
        include_tables (list, optional): List of specific tables to include. 
                                        If None, includes all tables
        exclude_tables (list, optional): List of tables to exclude
        include_data (bool): Whether to include table data. Defaults to True
        
    Returns:
        str: Path to the created SQL dump file
        
    Example:
        >>> export_sqlite_to_sql_dump_advanced(
        ...     'mydb.db',
        ...     'backup.sql',
        ...     include_tables=['users', 'products']
        ... )
        'backup.sql'
    """
    
    # Normalize database name
    if not db_name.endswith('.db'):
        db_path_full = os.path.join(db_path, f"{db_name}.db")
    else:
        db_path_full = os.path.join(db_path, db_name)
    
    # Check if database file exists
    if not os.path.exists(db_path_full):
        raise FileNotFoundError(f"Database file not found: {db_path_full}")
    
    # Set default output file name if not provided
    if output_file is None:
        db_name_base = db_name.replace('.db', '')
        output_file = f"{db_name_base}.sql"
    
    try:
        connection = sqlite3.connect(db_path_full)
        cursor = connection.cursor()
        
        # Get list of all tables
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
        )
        all_tables = [table[0] for table in cursor.fetchall()]
        
        # Filter tables based on include/exclude lists
        if include_tables:
            tables_to_dump = [t for t in all_tables if t in include_tables]
        else:
            tables_to_dump = all_tables
            
        if exclude_tables:
            tables_to_dump = [t for t in tables_to_dump if t not in exclude_tables]
        
        with open(output_file, 'w', encoding='utf-8') as f:
            # Write database creation statements
            f.write("-- SQL Dump exported from SQLite database\n")
            f.write(f"-- Database: {db_path_full}\n")
            f.write("-- Generated by Python SQLite Export\n\n")
            
            # Write table schemas and data
            for table in tables_to_dump:
                # Get CREATE TABLE statement
                cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name=?;", (table,))
                create_statement = cursor.fetchone()
                
                if create_statement:
                    f.write(f"\n{create_statement[0]};\n")
                    
                    # Write data if requested
                    if include_data:
                        cursor.execute(f"SELECT * FROM {table};")
                        rows = cursor.fetchall()
                        
                        if rows:
                            # Get column names
                            cursor.execute(f"PRAGMA table_info({table});")
                            columns = [col[1] for col in cursor.fetchall()]
                            
                            for row in rows:
                                # Format values for SQL
                                values = []
                                for val in row:
                                    if val is None:
                                        values.append("NULL")
                                    elif isinstance(val, str):
                                        values.append(f"'{val.replace(chr(39), chr(39)+chr(39))}'")
                                    else:
                                        values.append(str(val))
                                
                                insert_stmt = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(values)});\n"
                                f.write(insert_stmt)
        
        connection.close()
        
        print(f"Successfully exported {len(tables_to_dump)} table(s) to '{output_file}'")
        return output_file
        
    except sqlite3.DatabaseError as e:
        raise sqlite3.DatabaseError(f"Error reading database: {str(e)}")
    except IOError as e:
        raise IOError(f"Error writing to output file: {str(e)}")


# Example usage
if __name__ == "__main__":
    # Basic usage
    try:
        result = export_sqlite_to_sql_dump("example.db")
        print(f"Dump file created: {result}")
    except FileNotFoundError as e:
        print(f"Error: {e}")
    
    # Advanced usage with filtering
    try:
        result = export_sqlite_to_sql_dump_advanced(
            "example.db",
            "backup_filtered.sql",
            include_tables=["users", "products"],
            include_data=True
        )
        print(f"Filtered dump created: {result}")
    except FileNotFoundError as e:
        print(f"Error: {e}")

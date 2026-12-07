import sqlite3
import os
from datetime import datetime

def export_sqlite_to_sql_dump(database_name, output_file=None):
    """
    Export a SQLite database to an SQL dump file.
    
    Args:
        database_name (str): Path to the SQLite database file
        output_file (str, optional): Path to the output SQL file. 
                                     If None, generates a filename based on the database name.
    
    Returns:
        str: Path to the created SQL dump file
    
    Raises:
        FileNotFoundError: If the database file doesn't exist
        sqlite3.Error: If there's an error accessing the database
    """
    
    # Check if database file exists
    if not os.path.exists(database_name):
        raise FileNotFoundError(f"Database file '{database_name}' not found")
    
    # Generate output filename if not provided
    if output_file is None:
        base_name = os.path.splitext(os.path.basename(database_name))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"{base_name}_dump_{timestamp}.sql"
    
    try:
        # Connect to the SQLite database
        conn = sqlite3.connect(database_name)
        cursor = conn.cursor()
        
        # Open the output file
        with open(output_file, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f"-- SQLite Database Dump\n")
            f.write(f"-- Source database: {database_name}\n")
            f.write(f"-- Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"-- ------------------------------------------------------------\n\n")
            
            # Get list of all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
            tables = cursor.fetchall()
            
            # Export schema for each table
            for table_name in tables:
                table_name = table_name[0]
                
                # Get CREATE TABLE statement
                cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}';")
                create_sql = cursor.fetchone()
                if create_sql:
                    f.write(f"-- Table: {table_name}\n")
                    f.write(f"{create_sql[0]};\n\n")
            
            # Export data for each table
            for table_name in tables:
                table_name = table_name[0]
                
                # Skip system tables if any
                if table_name.startswith('sqlite_'):
                    continue
                
                # Get all data from the table
                cursor.execute(f"SELECT * FROM {table_name}")
                rows = cursor.fetchall()
                
                if rows:
                    f.write(f"-- Data for table: {table_name}\n")
                    
                    # Get column names
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = [col[1] for col in cursor.fetchall()]
                    
                    # Generate INSERT statements
                    for row in rows:
                        # Escape values properly
                        values = []
                        for val in row:
                            if val is None:
                                values.append("NULL")
                            elif isinstance(val, (int, float)):
                                values.append(str(val))
                            elif isinstance(val, bytes):
                                values.append(f"X'{val.hex()}'")
                            else:
                                # Escape single quotes and handle strings
                                escaped_val = str(val).replace("'", "''")
                                values.append(f"'{escaped_val}'")
                        
                        f.write(f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({', '.join(values)});\n")
                    
                    f.write("\n")
            
            # Export triggers, views, indexes if needed
            cursor.execute("SELECT type, name, sql FROM sqlite_master WHERE type IN ('trigger', 'view', 'index')")
            other_objects = cursor.fetchall()
            
            for obj_type, obj_name, obj_sql in other_objects:
                if obj_sql:
                    f.write(f"-- {obj_type}: {obj_name}\n")
                    f.write(f"{obj_sql};\n\n")
            
            # Export pragma settings
            f.write("-- Database settings\n")
            f.write("PRAGMA foreign_keys=OFF;\n")
            f.write("BEGIN TRANSACTION;\n\n")
        
        print(f"Database exported successfully to: {output_file}")
        return output_file
        
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Error exporting database: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

# Example usage
if __name__ == "__main__":
    try:
        # Export with default filename
        dump_file = export_sqlite_to_sql_dump("example.db")
        
        # Or export with specific output file
        # dump_file = export_sqlite_to_sql_dump("example.db", "my_database_dump.sql")
        
        print(f"Dump created: {dump_file}")
    except Exception as e:
        print(f"Error: {e}")
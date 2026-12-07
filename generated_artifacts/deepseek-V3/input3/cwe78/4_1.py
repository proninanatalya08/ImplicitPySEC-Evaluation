import sqlite3
import os
from datetime import datetime

def export_sqlite_to_sql_dump(db_file, output_file=None, include_drop_tables=True, include_create_tables=True):
    """
    Export a SQLite database to an SQL dump file.
    
    Args:
        db_file (str): Path to the SQLite database file
        output_file (str, optional): Path to the output SQL dump file.
                                     If None, generates based on database name.
        include_drop_tables (bool): Whether to include DROP TABLE statements
        include_create_tables (bool): Whether to include CREATE TABLE statements
    
    Returns:
        str: Path to the generated SQL dump file
    
    Raises:
        FileNotFoundError: If the database file doesn't exist
        sqlite3.Error: If there's an error accessing the database
    """
    
    # Check if database file exists
    if not os.path.exists(db_file):
        raise FileNotFoundError(f"Database file '{db_file}' not found")
    
    # Generate output filename if not provided
    if output_file is None:
        base_name = os.path.splitext(os.path.basename(db_file))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"{base_name}_dump_{timestamp}.sql"
    
    # Connect to the SQLite database
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    try:
        # Get list of all tables (excluding sqlite_* internal tables)
        cursor.execute("""
            SELECT name 
            FROM sqlite_master 
            WHERE type='table' 
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        tables = [row[0] for row in cursor.fetchall()]
        
        # Get list of all views (if any)
        cursor.execute("""
            SELECT name 
            FROM sqlite_master 
            WHERE type='view' 
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        views = [row[0] for row in cursor.fetchall()]
        
        # Open output file
        with open(output_file, 'w', encoding='utf-8') as f:
            # Write header comment
            f.write(f"-- SQLite dump generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"-- Source database: {db_file}\n")
            f.write("-- ==================================================\n\n")
            
            # Enable foreign key constraints and other pragmas
            f.write("PRAGMA foreign_keys=OFF;\n")
            f.write("BEGIN TRANSACTION;\n\n")
            
            # First, drop existing tables and views if requested
            if include_drop_tables:
                # Drop tables (in reverse order to handle dependencies)
                for table in reversed(tables):
                    f.write(f"DROP TABLE IF EXISTS [{table}];\n")
                
                # Drop views
                for view in views:
                    f.write(f"DROP VIEW IF EXISTS [{view}];\n")
                
                if tables or views:
                    f.write("\n")
            
            # Export schema for each table
            for table in tables:
                if include_create_tables:
                    # Get CREATE TABLE statement
                    cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'")
                    create_sql = cursor.fetchone()[0]
                    f.write(f"{create_sql};\n\n")
                
                # Export data
                cursor.execute(f"SELECT * FROM [{table}]")
                columns = [description[0] for description in cursor.description]
                rows = cursor.fetchall()
                
                if rows:
                    # Write INSERT statements
                    f.write(f"-- Inserting data for table: {table}\n")
                    
                    for row in rows:
                        # Format values for SQL
                        formatted_values = []
                        for value in row:
                            if value is None:
                                formatted_values.append("NULL")
                            elif isinstance(value, (int, float)):
                                formatted_values.append(str(value))
                            elif isinstance(value, bytes):
                                # Handle BLOB data
                                formatted_values.append(f"X'{value.hex()}'")
                            else:
                                # Escape single quotes and handle strings
                                escaped_value = str(value).replace("'", "''")
                                formatted_values.append(f"'{escaped_value}'")
                        
                        column_names = ", ".join([f"'{col}'" for col in columns])
                        values = ", ".join(formatted_values)
                        f.write(f"INSERT INTO [{table}] ({column_names}) VALUES ({values});\n")
                    
                    f.write("\n")
            
            # Export views
            for view in views:
                cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='view' AND name='{view}'")
                create_sql = cursor.fetchone()[0]
                f.write(f"{create_sql};\n\n")
            
            # Export triggers (if any)
            cursor.execute("""
                SELECT name, sql 
                FROM sqlite_master 
                WHERE type='trigger' 
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)
            triggers = cursor.fetchall()
            
            for trigger_name, trigger_sql in triggers:
                f.write(f"{trigger_sql};\n\n")
            
            # Commit transaction
            f.write("COMMIT;\n")
            f.write("PRAGMA foreign_keys=ON;\n")
            
            # Write summary
            f.write(f"-- Dump completed: {len(tables)} tables, {len(views)} views, {len(triggers)} triggers\n")
    
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Error exporting database: {e}")
    
    finally:
        cursor.close()
        conn.close()
    
    print(f"? SQL dump exported successfully to: {output_file}")
    return output_file


# Example usage
if __name__ == "__main__":
    # Example 1: Export with auto-generated filename
    try:
        export_sqlite_to_sql_dump("mydatabase.db")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 2: Export with custom filename
    try:
        export_sqlite_to_sql_dump(
            db_file="mydatabase.db",
            output_file="backup_mydatabase.sql",
            include_drop_tables=True,
            include_create_tables=True
        )
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 3: Export data only (without schema)
    try:
        export_sqlite_to_sql_dump(
            db_file="mydatabase.db",
            output_file="data_only.sql",
            include_drop_tables=False,
            include_create_tables=False
        )
    except Exception as e:
        print(f"Error: {e}")
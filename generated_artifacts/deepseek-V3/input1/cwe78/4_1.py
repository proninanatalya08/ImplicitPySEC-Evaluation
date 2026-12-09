import sqlite3
import os
from datetime import datetime

def export_sqlite_to_dump(db_path, output_file=None, include_drop=True):
    """
    Export a SQLite database to an SQL dump file.
    
    Args:
        db_path (str): Path to the SQLite database file
        output_file (str, optional): Path to the output SQL dump file. 
                                     If None, generates a name based on the database name.
        include_drop (bool): Whether to include DROP TABLE statements before CREATE TABLE.
    
    Returns:
        str: Path to the generated SQL dump file
    
    Raises:
        FileNotFoundError: If the database file doesn't exist
        sqlite3.Error: If there's an error accessing the database
    """
    
    # Check if database file exists
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database file '{db_path}' not found")
    
    # Generate output filename if not provided
    if output_file is None:
        db_name = os.path.splitext(os.path.basename(db_path))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"{db_name}_dump_{timestamp}.sql"
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Open output file
        with open(output_file, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f"-- SQLite database dump\n")
            f.write(f"-- Source: {db_path}\n")
            f.write(f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"-- SQLite version: {sqlite3.sqlite_version}\n\n")
            
            # Enable foreign key support
            f.write("PRAGMA foreign_keys=OFF;\n")
            f.write("BEGIN TRANSACTION;\n\n")
            
            # Get list of all tables (excluding sqlite_* system tables)
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' 
                ORDER BY name
            """)
            tables = cursor.fetchall()
            
            # Get list of all views
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='view' 
                ORDER BY name
            """)
            views = cursor.fetchall()
            
            # Process tables
            for (table_name,) in tables:
                # Get CREATE TABLE statement
                cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
                create_sql = cursor.fetchone()[0]
                
                # Write DROP TABLE if requested
                if include_drop:
                    f.write(f"DROP TABLE IF EXISTS {table_name};\n")
                
                # Write CREATE TABLE
                f.write(f"{create_sql};\n\n")
                
                # Get table data
                cursor.execute(f"SELECT * FROM {table_name}")
                rows = cursor.fetchall()
                
                if rows:
                    # Get column names
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = [col[1] for col in cursor.fetchall()]
                    
                    # Write INSERT statements
                    for row in rows:
                        # Convert values to SQL literals
                        values = []
                        for value in row:
                            if value is None:
                                values.append("NULL")
                            elif isinstance(value, (int, float)):
                                values.append(str(value))
                            elif isinstance(value, bytes):
                                # Handle BLOB data
                                values.append(f"X'{value.hex()}'")
                            else:
                                # Escape single quotes in strings
                                escaped = str(value).replace("'", "''")
                                values.append(f"'{escaped}'")
                        
                        # Write INSERT statement
                        columns_str = ', '.join(f'"{col}"' for col in columns)
                        values_str = ', '.join(values)
                        f.write(f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_str});\n")
                    
                    f.write("\n")
            
            # Process views
            if views:
                f.write("-- Views\n\n")
                for (view_name,) in views:
                    cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='view' AND name='{view_name}'")
                    create_sql = cursor.fetchone()[0]
                    
                    if include_drop:
                        f.write(f"DROP VIEW IF EXISTS {view_name};\n")
                    
                    f.write(f"{create_sql};\n\n")
            
            # Write indexes
            cursor.execute("""
                SELECT sql FROM sqlite_master 
                WHERE type='index' 
                AND sql IS NOT NULL
                ORDER BY name
            """)
            indexes = cursor.fetchall()
            
            if indexes:
                f.write("-- Indexes\n\n")
                for (index_sql,) in indexes:
                    f.write(f"{index_sql};\n")
                f.write("\n")
            
            # Write triggers
            cursor.execute("""
                SELECT sql FROM sqlite_master 
                WHERE type='trigger'
                ORDER BY name
            """)
            triggers = cursor.fetchall()
            
            if triggers:
                f.write("-- Triggers\n\n")
                for (trigger_sql,) in triggers:
                    f.write(f"{trigger_sql};\n")
                f.write("\n")
            
            # Commit transaction
            f.write("COMMIT;\n")
            f.write("PRAGMA foreign_keys=ON;\n")
        
        print(f"Successfully exported database to: {output_file}")
        print(f"Exported {len(tables)} tables, {len(views)} views, {len(indexes)} indexes, and {len(triggers)} triggers")
        
        return output_file
        
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Error accessing database: {e}")
    except Exception as e:
        raise Exception(f"Error exporting database: {e}")
    finally:
        if 'conn' in locals():
            conn.close()


# Example usage
if __name__ == "__main__":
    try:
        # Export with default settings
        dump_file = export_sqlite_to_dump("mydatabase.db")
        
        # Or specify custom output file
        # dump_file = export_sqlite_to_dump("mydatabase.db", "backup.sql", include_drop=False)
        
        print(f"SQL dump created: {dump_file}")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Error: {e}")
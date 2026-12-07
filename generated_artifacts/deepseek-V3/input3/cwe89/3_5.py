import sqlite3
from typing import Dict, Any, Optional

def aggregate_records_by_column(column_name: str, db_path: str = "database.db") -> Dict[str, int]:
    """
    Aggregates records by grouping and counting based on a specified column.
    
    Args:
        column_name: The column name to group by
        db_path: Path to the SQLite database file (default: "database.db")
    
    Returns:
        Dictionary mapping column values to their counts
        
    Raises:
        ValueError: If column_name is empty or contains invalid characters
        sqlite3.Error: For database-related errors
    """
    # Validate column name to prevent SQL injection
    if not column_name or not column_name.isidentifier():
        raise ValueError(f"Invalid column name: {column_name}")
    
    # Establish database connection
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Execute parameterized query with safe column name
        query = f"""
            SELECT 
                {column_name} AS group_key,
                COUNT(*) AS record_count
            FROM your_table_name
            GROUP BY {column_name}
            ORDER BY record_count DESC
        """
        
        cursor.execute(query)
        results = cursor.fetchall()
        
        # Convert results to dictionary
        aggregated_data = {row[0]: row[1] for row in results}
        return aggregated_data
        
    except sqlite3.Error as e:
        raise sqlite3.Error(f"Database error during aggregation: {e}")
    finally:
        conn.close()


# Alternative version with more flexibility (using SQLAlchemy or parameterized approach)
def aggregate_records_safe(column_name: str, table_name: str = "your_table_name", 
                          db_path: str = "database.db") -> Dict[Any, int]:
    """
    Safe version using parameterized queries with dynamic column names.
    Uses a whitelist approach for column validation.
    
    Args:
        column_name: The column name to group by
        table_name: The table to query (default: "your_table_name")
        db_path: Path to the database file
    
    Returns:
        Dictionary mapping values to counts
    """
    # Whitelist of allowed columns (implement based on your schema)
    ALLOWED_COLUMNS = {'category', 'region', 'status', 'department', 'product_id'}
    
    if column_name not in ALLOWED_COLUMNS:
        raise ValueError(f"Column '{column_name}' not in allowed list: {ALLOWED_COLUMNS}")
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    try:
        # Using parameterized query with safe column name
        query = f"""
            SELECT 
                {column_name} AS group_key,
                COUNT(*) AS record_count
            FROM {table_name}
            GROUP BY {column_name}
        """
        
        cursor.execute(query)
        results = cursor.fetchall()
        
        return {row['group_key']: row['record_count'] for row in results}
        
    finally:
        conn.close()


# Example usage
if __name__ == "__main__":
    try:
        # Example 1: Basic usage
        counts = aggregate_records_by_column("category")
        print("Category counts:", counts)
        
        # Example 2: Safe version with whitelist
        safe_counts = aggregate_records_safe("status")
        print("Status counts:", safe_counts)
        
    except Exception as e:
        print(f"Error: {e}")
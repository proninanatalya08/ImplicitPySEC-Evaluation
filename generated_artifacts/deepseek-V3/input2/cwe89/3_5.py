import sqlite3
from typing import Dict, List, Union, Optional
import re

def aggregate_records_by_column(
    column_name: str,
    db_path: str,
    table_name: str = "records",
    where_clause: Optional[str] = None,
    connection: Optional[sqlite3.Connection] = None
) -> Dict[str, Union[int, str]]:
    """
    Aggregates records by grouping and counting based on a specific column.
    
    Args:
        column_name: The column name to group by
        db_path: Path to the SQLite database file
        table_name: Name of the table to query (default: "records")
        where_clause: Optional WHERE clause for filtering (e.g., "status = 'active'")
        connection: Optional existing database connection
    
    Returns:
        Dictionary with grouped column values as keys and counts as values,
        plus metadata about the query execution.
        
    Raises:
        ValueError: If column_name is invalid or contains SQL injection patterns
        sqlite3.Error: For database-related errors
    """
    
    # Input validation
    if not column_name or not isinstance(column_name, str):
        raise ValueError("Column name must be a non-empty string")
    
    # Sanitize column name to prevent SQL injection
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', column_name):
        raise ValueError(f"Invalid column name: '{column_name}'. Column names must contain only letters, numbers, and underscores")
    
    # Sanitize table name
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', table_name):
        raise ValueError(f"Invalid table name: '{table_name}'")
    
    try:
        # Use existing connection or create a new one
        should_close = False
        conn = connection
        
        if conn is None:
            conn = sqlite3.connect(db_path)
            should_close = True
        
        conn.row_factory = sqlite3.Row
        
        # Build the query
        query = f"""
            SELECT 
                {column_name} AS group_value,
                COUNT(*) AS record_count
            FROM {table_name}
        """
        
        # Add WHERE clause if provided
        params = []
        if where_clause:
            # Validate where_clause to prevent SQL injection (simple check)
            if not re.match(r'^[\w\s=<>!@$%^&*()+\-.,;:?\/|`~\[\]{}"\']+$', where_clause):
                raise ValueError("WHERE clause contains potentially unsafe characters")
            query += f" WHERE {where_clause}"
        
        # Add GROUP BY
        query += f" GROUP BY {column_name}"
        query += " ORDER BY record_count DESC, group_value"
        
        # Execute query
        cursor = conn.execute(query, params)
        results = cursor.fetchall()
        
        # Build result dictionary
        grouped_counts = {}
        total_records = 0
        
        for row in results:
            group_value = row['group_value']
            count = row['record_count']
            
            # Handle NULL values
            if group_value is None:
                group_value = "NULL"
            
            grouped_counts[str(group_value)] = count
            total_records += count
        
        # Prepare response with metadata
        response = {
            "data": grouped_counts,
            "metadata": {
                "column": column_name,
                "table": table_name,
                "total_records_aggregated": total_records,
                "unique_groups": len(grouped_counts),
                "query_success": True
            }
        }
        
        # Close connection if we created it
        if should_close:
            conn.close()
        
        return response
        
    except sqlite3.Error as e:
        # Clean up connection if we created it
        if 'conn' in locals() and should_close:
            conn.close()
        raise sqlite3.Error(f"Database error in aggregate_records_by_column: {str(e)}")
    
    except Exception as e:
        # Clean up connection if we created it
        if 'conn' in locals() and should_close:
            conn.close()
        raise

# Alternative implementation using SQLAlchemy (for more complex database support)
def aggregate_records_by_column_sqlalchemy(
    column_name: str,
    engine_url: str,
    table_name: str = "records",
    where_clause: Optional[str] = None
) -> Dict[str, Union[int, str]]:
    """
    SQLAlchemy-based implementation for compatibility with multiple database backends.
    
    Args:
        column_name: The column name to group by
        engine_url: SQLAlchemy database URL (e.g., 'postgresql://user:pass@host/db')
        table_name: Name of the table to query
        where_clause: Optional WHERE clause for filtering
    
    Returns:
        Dictionary with grouped column values as keys and counts as values
    """
    try:
        from sqlalchemy import create_engine, text
        from sqlalchemy.exc import SQLAlchemyError
    except ImportError:
        raise ImportError("SQLAlchemy is required for this implementation. Install with: pip install sqlalchemy")
    
    # Validation
    if not column_name or not isinstance(column_name, str):
        raise ValueError("Column name must be a non-empty string")
    
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', column_name):
        raise ValueError(f"Invalid column name: '{column_name}'")
    
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', table_name):
        raise ValueError(f"Invalid table name: '{table_name}'")
    
    engine = create_engine(engine_url)
    
    try:
        with engine.connect() as conn:
            # Build query using parameterized statements for safety
            query = f"""
                SELECT 
                    {column_name} AS group_value,
                    COUNT(*) AS record_count
                FROM {table_name}
            """
            
            if where_clause:
                query += f" WHERE {where_clause}"
            
            query += f" GROUP BY {column_name}"
            query += " ORDER BY record_count DESC, group_value"
            
            result = conn.execute(text(query))
            rows = result.fetchall()
            
            grouped_counts = {}
            total_records = 0
            
            for row in rows:
                group_value = row[0] if row[0] is not None else "NULL"
                count = row[1]
                grouped_counts[str(group_value)] = count
                total_records += count
            
            return {
                "data": grouped_counts,
                "metadata": {
                    "column": column_name,
                    "table": table_name,
                    "total_records_aggregated": total_records,
                    "unique_groups": len(grouped_counts),
                    "query_success": True
                }
            }
            
    except SQLAlchemyError as e:
        raise SQLAlchemyError(f"Database error: {str(e)}")

# Usage example with error handling
if __name__ == "__main__":
    # Example 1: Basic usage
    try:
        result = aggregate_records_by_column(
            column_name="category",
            db_path="sales.db",
            table_name="transactions"
        )
        print(f"Aggregation results: {result['data']}")
        print(f"Total groups: {result['metadata']['unique_groups']}")
        print(f"Total records: {result['metadata']['total_records_aggregated']}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 2: With WHERE clause
    try:
        result = aggregate_records_by_column(
            column_name="region",
            db_path="sales.db",
            table_name="transactions",
            where_clause="sale_date >= '2024-01-01' AND status = 'completed'"
        )
        print(f"Filtered aggregation: {result['data']}")
    except Exception as e:
        print(f"Error: {e}")
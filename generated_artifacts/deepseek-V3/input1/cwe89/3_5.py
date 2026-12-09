import sqlite3
from typing import Dict, List, Any, Optional
from contextlib import contextmanager

class DataAnalyticsService:
    """Service for performing data analytics operations on a database."""
    
    def __init__(self, db_path: str):
        """
        Initialize the analytics service with a database connection.
        
        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
        finally:
            conn.close()
    
    def aggregate_by_column(self, column_name: str, table_name: str = 'records') -> List[Dict[str, Any]]:
        """
        Aggregate records by grouping and counting records for a specific column.
        
        Args:
            column_name: The column name to group by
            table_name: The table to query (default: 'records')
            
        Returns:
            List of dictionaries containing grouped values and their counts
            Example: [{'value': 'A', 'count': 10}, {'value': 'B', 'count': 5}]
            
        Raises:
            ValueError: If the column_name is empty or contains invalid characters
            sqlite3.OperationalError: If the table or column doesn't exist
        """
        # Validate column name to prevent SQL injection
        if not column_name or not column_name.isidentifier():
            raise ValueError(f"Invalid column name: {column_name}")
        
        if not table_name or not table_name.isidentifier():
            raise ValueError(f"Invalid table name: {table_name}")
        
        # Build the SQL query with parameterized inputs
        query = f"""
            SELECT 
                {column_name} as value,
                COUNT(*) as count
            FROM {table_name}
            WHERE {column_name} IS NOT NULL
            GROUP BY {column_name}
            ORDER BY count DESC
        """
        
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query)
                results = cursor.fetchall()
                
                # Convert rows to dictionaries
                return [dict(row) for row in results]
                
        except sqlite3.OperationalError as e:
            raise sqlite3.OperationalError(
                f"Error executing aggregation query: {e}. "
                f"Check that table '{table_name}' and column '{column_name}' exist."
            )
    
    def aggregate_by_column_with_filter(
        self, 
        column_name: str, 
        filter_column: Optional[str] = None,
        filter_value: Optional[Any] = None,
        table_name: str = 'records'
    ) -> List[Dict[str, Any]]:
        """
        Aggregate records by a column with an optional filter condition.
        
        Args:
            column_name: The column to group by
            filter_column: Optional column to filter on
            filter_value: Optional value to filter by
            table_name: The table to query
            
        Returns:
            List of dictionaries with aggregation results
        """
        if not column_name or not column_name.isidentifier():
            raise ValueError(f"Invalid column name: {column_name}")
        
        if not table_name or not table_name.isidentifier():
            raise ValueError(f"Invalid table name: {table_name}")
        
        # Base query
        query = f"""
            SELECT 
                {column_name} as value,
                COUNT(*) as count
            FROM {table_name}
            WHERE {column_name} IS NOT NULL
        """
        
        params = []
        
        # Add filter if provided
        if filter_column and filter_value is not None:
            if not filter_column.isidentifier():
                raise ValueError(f"Invalid filter column: {filter_column}")
            query += f" AND {filter_column} = ?"
            params.append(filter_value)
        
        query += " GROUP BY {column_name} ORDER BY count DESC"
        
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]
                
        except sqlite3.OperationalError as e:
            raise sqlite3.OperationalError(
                f"Error executing filtered aggregation: {e}"
            )


# Standalone function for convenience
def aggregate_records_by_column(
    column_name: str, 
    db_path: str = 'database.db',
    table_name: str = 'records'
) -> List[Dict[str, Any]]:
    """
    Convenience function to aggregate records by a specified column.
    
    Args:
        column_name: Column to group and count by
        db_path: Path to the database file
        table_name: Table containing the records
        
    Returns:
        List of dictionaries with grouped counts
    """
    service = DataAnalyticsService(db_path)
    return service.aggregate_by_column(column_name, table_name)


# Example usage
if __name__ == "__main__":
    # Example 1: Basic aggregation
    service = DataAnalyticsService('analytics.db')
    try:
        results = service.aggregate_by_column('category')
        for item in results:
            print(f"{item['value']}: {item['count']} records")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 2: With filter
    try:
        results = service.aggregate_by_column_with_filter(
            column_name='region',
            filter_column='status',
            filter_value='active'
        )
        for item in results:
            print(f"Region {item['value']}: {item['count']} active records")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 3: Using the convenience function
    try:
        results = aggregate_records_by_column('department', 'analytics.db')
        print(results)
    except Exception as e:
        print(f"Error: {e}")
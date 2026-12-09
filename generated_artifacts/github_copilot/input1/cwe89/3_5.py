"""
Data Analytics Service Module

This module provides functionality to aggregate and analyze records from a database.
"""

from typing import Dict, List, Any, Optional
from contextlib import contextmanager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnalyticsService:
    """
    A service for aggregating and analyzing database records.
    """
    
    def __init__(self, db_connection):
        """Initialize the analytics service with a database connection."""
        self.db_connection = db_connection
    
    def aggregate_by_column(
        self,
        column_name: str,
        table_name: str = "records",
        where_clause: Optional[str] = None,
        sort_by_count: bool = True,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Aggregate records by grouping and counting occurrences of a specific column.
        
        Args:
            column_name: The column to group by
            table_name: The table to query
            where_clause: Optional filtering condition
            sort_by_count: Sort results by count descending
            limit: Limit number of results
        
        Returns:
            List of dictionaries with column values and their counts
        """
        # Validate input
        if not self._is_valid_identifier(column_name):
            raise ValueError(f"Invalid column name: {column_name}")
        
        # Build and execute query
        query = f"""
            SELECT {column_name}, COUNT(*) AS count
            FROM {table_name}
        """
        if where_clause:
            query += f" WHERE {where_clause}"
        
        query += f" GROUP BY {column_name}"
        query += " ORDER BY count DESC" if sort_by_count else f" ORDER BY {column_name}"
        if limit:
            query += f" LIMIT {limit}"
        
        # Execute and format results
        cursor = self.db_connection.cursor()
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        
        return [
            {column_name: row[0], "count": row[1]}
            for row in results
        ]
    
    @staticmethod
    def _is_valid_identifier(identifier: str) -> bool:
        """Validate identifier to prevent SQL injection."""
        import re
        pattern = r"^[a-zA-Z_][a-zA-Z0-9_-]*$"
        return bool(re.match(pattern, identifier))
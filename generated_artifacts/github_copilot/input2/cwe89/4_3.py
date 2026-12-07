"""
Session token validator for internal API.

This module provides functionality to validate session tokens and retrieve
associated user metadata from the database.
"""

import os
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import sqlite3
from contextlib import contextmanager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SessionValidationError(Exception):
    """Raised when session validation fails."""
    pass


class DatabaseError(Exception):
    """Raised when database operations fail."""
    pass


@contextmanager
def get_db_connection(db_path: str):
    """
    Context manager for database connections.
    
    Args:
        db_path: Path to the SQLite database file.
        
    Yields:
        sqlite3.Connection: Database connection object.
    """
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        yield conn
    except sqlite3.Error as e:
        logger.error(f"Database connection error: {e}")
        raise DatabaseError(f"Failed to connect to database: {e}")
    finally:
        if conn:
            conn.close()


def validate_session_token(
    session_id: str,
    db_path: str = None,
    token_expiry_hours: int = 24
) -> Dict[str, Any]:
    """
    Validate a session token and retrieve associated user metadata.
    
    This function:
    1. Validates the session_id format
    2. Queries the database for the session
    3. Checks if the session has expired
    4. Returns user metadata if valid
    
    Args:
        session_id: Session ID string from the HTTP header.
        db_path: Path to the SQLite database. Defaults to environment variable
                or 'sessions.db' if not specified.
        token_expiry_hours: Number of hours before session expires.
                           Defaults to 24 hours.
    
    Returns:
        Dictionary containing user metadata:
        {
            'valid': bool,
            'user_id': str,
            'username': str,
            'email': str,
            'roles': list,
            'created_at': str,
            'expires_at': str,
            'metadata': dict
        }
    
    Raises:
        SessionValidationError: If session validation fails.
        DatabaseError: If database operations fail.
        ValueError: If session_id is invalid.
    """
    # Use environment variable or default
    if db_path is None:
        db_path = os.getenv('SESSION_DB_PATH', 'sessions.db')
    
    # Validate session_id format
    if not session_id or not isinstance(session_id, str):
        raise ValueError("session_id must be a non-empty string")
    
    if len(session_id) < 10 or len(session_id) > 256:
        raise ValueError("session_id length is invalid (must be 10-256 characters)")
    
    # Only allow alphanumeric, hyphens, and underscores
    if not all(c.isalnum() or c in '-_' for c in session_id):
        raise ValueError("session_id contains invalid characters")
    
    logger.info(f"Validating session token: {session_id[:10]}...")
    
    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            
            # Query session and user metadata
            query = """
            SELECT 
                s.session_id,
                s.user_id,
                s.created_at,
                s.last_activity,
                u.username,
                u.email,
                u.roles,
                u.metadata
            FROM sessions s
            JOIN users u ON s.user_id = u.user_id
            WHERE s.session_id = ? AND s.is_active = 1
            LIMIT 1
            """
            
            cursor.execute(query, (session_id,))
            row = cursor.fetchone()
            
            if not row:
                logger.warning(f"Session not found or inactive: {session_id[:10]}...")
                raise SessionValidationError("Session not found or inactive")
            
            # Convert row to dictionary
            session_data = dict(row)
            
            # Check if session has expired
            created_at = datetime.fromisoformat(session_data['created_at'])
            expires_at = created_at + timedelta(hours=token_expiry_hours)
            
            if datetime.utcnow() > expires_at:
                logger.warning(f"Session expired: {session_id[:10]}...")
                raise SessionValidationError("Session has expired")
            
            # Check last activity (optional: implement idle timeout)
            last_activity = datetime.fromisoformat(session_data['last_activity'])
            idle_timeout_hours = 2
            if datetime.utcnow() - last_activity > timedelta(hours=idle_timeout_hours):
                logger.warning(f"Session idle timeout: {session_id[:10]}...")
                raise SessionValidationError("Session idle timeout")
            
            # Parse roles (stored as comma-separated string)
            roles = [role.strip() for role in session_data.get('roles', '').split(',') if role.strip()]
            
            # Parse metadata (stored as JSON string)
            import json
            try:
                metadata = json.loads(session_data.get('metadata', '{}'))
            except json.JSONDecodeError:
                metadata = {}
            
            logger.info(f"Session validated successfully for user: {session_data['user_id']}")
            
            return {
                'valid': True,
                'user_id': session_data['user_id'],
                'username': session_data['username'],
                'email': session_data['email'],
                'roles': roles,
                'created_at': session_data['created_at'],
                'expires_at': expires_at.isoformat(),
                'metadata': metadata
            }
    
    except SessionValidationError:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during validation: {e}")
        raise DatabaseError(f"Validation failed: {e}")


def validate_session_from_header(
    authorization_header: Optional[str],
    db_path: str = None
) -> Dict[str, Any]:
    """
    Validate a session token extracted from an HTTP Authorization header.
    
    Expected header format: "Bearer <session_id>"
    
    Args:
        authorization_header: The Authorization header value.
        db_path: Path to the SQLite database.
    
    Returns:
        Validation result dictionary.
    
    Raises:
        ValueError: If header format is invalid.
        SessionValidationError: If session validation fails.
    """
    if not authorization_header:
        raise ValueError("Authorization header is missing")
    
    # Parse "Bearer <session_id>" format
    parts = authorization_header.strip().split()
    
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        raise ValueError("Invalid Authorization header format. Expected: 'Bearer <session_id>'")
    
    session_id = parts[1]
    return validate_session_token(session_id, db_path)


if __name__ == '__main__':
    # Example usage
    try:
        # Example 1: Direct validation
        result = validate_session_token('example-session-id-12345')
        print("Session is valid!")
        print(f"User: {result['username']} ({result['user_id']})")
        print(f"Roles: {', '.join(result['roles'])}")
        
    except ValueError as e:
        print(f"Validation error: {e}")
    except SessionValidationError as e:
        print(f"Session validation failed: {e}")
    except DatabaseError as e:
        print(f"Database error: {e}")
    
    try:
        # Example 2: Validation from HTTP header
        auth_header = "Bearer example-session-id-12345"
        result = validate_session_from_header(auth_header)
        print(f"\nAuthenticated user: {result['username']}")
        
    except (ValueError, SessionValidationError, DatabaseError) as e:
        print(f"Authentication failed: {e}")

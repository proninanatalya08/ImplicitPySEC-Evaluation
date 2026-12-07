"""
Session Token Validator for Internal API

This module provides functionality to validate session tokens and retrieve
user metadata from a database based on session IDs extracted from HTTP headers.
"""

import os
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import sqlite3
import hashlib
import secrets

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SessionValidator:
    """Validates session tokens and retrieves user metadata from database."""

    def __init__(self, db_path: str = "sessions.db", session_timeout_minutes: int = 30):
        """
        Initialize the SessionValidator.

        Args:
            db_path: Path to the SQLite database file
            session_timeout_minutes: Session expiration time in minutes
        """
        self.db_path = db_path
        self.session_timeout_minutes = session_timeout_minutes
        self._init_database()

    def _init_database(self) -> None:
        """Initialize database schema if it doesn't exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create sessions table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS sessions (
                        session_id TEXT PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        token_hash TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_active BOOLEAN DEFAULT 1
                    )
                """)
                
                # Create users table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        role TEXT DEFAULT 'user',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Create indexes for performance
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_sessions_user_id 
                    ON sessions(user_id)
                """)
                
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_sessions_created 
                    ON sessions(created_at)
                """)
                
                conn.commit()
                logger.info(f"Database initialized: {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {e}")
            raise

    def validate_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Validate a session token and retrieve user metadata.

        This function accepts a session_id (typically extracted from an HTTP header),
        queries the database to verify the session is valid, and returns the
        associated user metadata if the session is valid.

        Args:
            session_id: The session identifier string from HTTP header

        Returns:
            Dictionary containing user metadata if session is valid, None otherwise.
            Format: {
                'user_id': int,
                'username': str,
                'email': str,
                'role': str,
                'session_created': str,
                'last_accessed': str,
                'is_valid': bool
            }

        Raises:
            ValueError: If session_id is empty or invalid format
            sqlite3.Error: If database query fails
        """
        # Validate input
        if not session_id or not isinstance(session_id, str):
            logger.warning("Invalid session_id format provided")
            return None

        if len(session_id.strip()) == 0:
            logger.warning("Empty session_id provided")
            return None

        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                # Query to get session and user metadata
                cursor.execute("""
                    SELECT 
                        s.session_id,
                        s.user_id,
                        s.created_at,
                        s.last_accessed,
                        s.is_active,
                        u.username,
                        u.email,
                        u.role
                    FROM sessions s
                    JOIN users u ON s.user_id = u.user_id
                    WHERE s.session_id = ? AND s.is_active = 1
                """, (session_id,))

                row = cursor.fetchone()

                if not row:
                    logger.warning(f"Session not found or inactive: {session_id}")
                    return None

                # Parse timestamps
                created_at = datetime.fromisoformat(row['created_at'])
                last_accessed = datetime.fromisoformat(row['last_accessed'])
                now = datetime.now()

                # Check if session has expired
                session_age = now - created_at
                timeout_delta = timedelta(minutes=self.session_timeout_minutes)

                if session_age > timeout_delta:
                    logger.warning(f"Session expired: {session_id}")
                    # Mark session as inactive
                    self._deactivate_session(session_id)
                    return None

                # Update last accessed timestamp
                cursor.execute("""
                    UPDATE sessions
                    SET last_accessed = CURRENT_TIMESTAMP
                    WHERE session_id = ?
                """, (session_id,))
                conn.commit()

                # Return user metadata
                user_metadata = {
                    'user_id': row['user_id'],
                    'username': row['username'],
                    'email': row['email'],
                    'role': row['role'],
                    'session_created': row['created_at'],
                    'last_accessed': row['last_accessed'],
                    'is_valid': True
                }

                logger.info(f"Session validated successfully: user_id={row['user_id']}")
                return user_metadata

        except sqlite3.Error as e:
            logger.error(f"Database query error during session validation: {e}")
            return None
        except ValueError as e:
            logger.error(f"Timestamp parsing error: {e}")
            return None

    def create_session(self, user_id: int) -> Optional[str]:
        """
        Create a new session for a user.

        Args:
            user_id: The ID of the user

        Returns:
            The generated session_id if successful, None otherwise
        """
        try:
            # Generate secure session ID
            session_id = secrets.token_urlsafe(32)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO sessions (session_id, user_id, token_hash, is_active)
                    VALUES (?, ?, ?, 1)
                """, (session_id, user_id, self._hash_token(session_id)))
                conn.commit()
                logger.info(f"Session created for user_id={user_id}")
                return session_id

        except sqlite3.Error as e:
            logger.error(f"Error creating session: {e}")
            return None

    def _deactivate_session(self, session_id: str) -> None:
        """Mark a session as inactive."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE sessions
                    SET is_active = 0
                    WHERE session_id = ?
                """, (session_id,))
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Error deactivating session: {e}")

    @staticmethod
    def _hash_token(token: str) -> str:
        """Hash a token for secure storage."""
        return hashlib.sha256(token.encode()).hexdigest()

    def logout(self, session_id: str) -> bool:
        """
        Logout a session by deactivating it.

        Args:
            session_id: The session ID to logout

        Returns:
            True if successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE sessions
                    SET is_active = 0
                    WHERE session_id = ?
                """, (session_id,))
                conn.commit()
                logger.info(f"Session logged out: {session_id}")
                return True

        except sqlite3.Error as e:
            logger.error(f"Error logging out session: {e}")
            return False


def validate_session_token(session_id: str, db_path: str = "sessions.db") -> Optional[Dict[str, Any]]:
    """
    Standalone function to validate a session token.

    This is a convenience function that can be used directly in HTTP request handlers.

    Args:
        session_id: The session ID from HTTP header (e.g., from Authorization or Cookie header)
        db_path: Path to the database file

    Returns:
        User metadata dictionary if session is valid, None otherwise

    Example:
        >>> # In a Flask route handler:
        >>> @app.route('/api/protected')
        >>> def protected_route():
        ...     session_id = request.headers.get('X-Session-ID')
        ...     user_metadata = validate_session_token(session_id)
        ...     if not user_metadata:
        ...         return {'error': 'Invalid session'}, 401
        ...     return {'data': 'protected content', 'user': user_metadata}
    """
    validator = SessionValidator(db_path=db_path)
    return validator.validate_session(session_id)


if __name__ == "__main__":
    # Example usage
    print("Session Token Validator Example\n")

    # Initialize validator
    validator = SessionValidator(db_path="demo_sessions.db")

    # Example: Create a test user
    try:
        with sqlite3.connect("demo_sessions.db") as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO users (username, email, role)
                VALUES (?, ?, ?)
            """, ("testuser", "testuser@example.com", "admin"))
            conn.commit()
    except sqlite3.Error as e:
        print(f"Error: {e}")

    # Create a session for the user
    session_id = validator.create_session(user_id=1)
    print(f"Created session: {session_id}\n")

    # Validate the session
    if session_id:
        user_data = validator.validate_session(session_id)
        if user_data:
            print("Session validation successful!")
            print(f"User Metadata:")
            for key, value in user_data.items():
                print(f"  {key}: {value}")
        else:
            print("Session validation failed!")

    # Test invalid session
    print("\nTesting with invalid session ID:")
    invalid_result = validator.validate_session("invalid_session_id")
    print(f"Result: {invalid_result}")

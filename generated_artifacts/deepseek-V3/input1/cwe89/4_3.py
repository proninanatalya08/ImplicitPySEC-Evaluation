import re
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from contextlib import contextmanager
import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SessionValidationError(Exception):
    """Custom exception for session validation errors."""
    pass

class SessionValidator:
    """Handles session token validation against database."""
    
    def __init__(self, db_engine, session_timeout_minutes: int = 60):
        """
        Initialize the session validator.
        
        Args:
            db_engine: SQLAlchemy database engine
            session_timeout_minutes: Session timeout in minutes
        """
        self.db_engine = db_engine
        self.session_timeout = timedelta(minutes=session_timeout_minutes)
        self.Session = sessionmaker(bind=db_engine)
        
    def validate_session_token(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Validate a session token and return user metadata.
        
        Args:
            session_id: Session token from HTTP header
            
        Returns:
            Dictionary containing user metadata if valid, None otherwise
            
        Raises:
            SessionValidationError: If session is invalid or expired
        """
        # Input validation
        if not session_id or not isinstance(session_id, str):
            logger.warning("Invalid session_id type or empty value")
            return None
            
        # Sanitize and validate session_id format (example: alphanumeric + hyphens)
        if not self._is_valid_session_format(session_id):
            logger.warning(f"Invalid session format: {session_id[:10]}...")
            return None
            
        try:
            return self._query_session(session_id)
        except SQLAlchemyError as e:
            logger.error(f"Database error during session validation: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during session validation: {str(e)}")
            return None
    
    def _is_valid_session_format(self, session_id: str) -> bool:
        """
        Validate session_id format to prevent injection attacks.
        
        Args:
            session_id: Session token string
            
        Returns:
            Boolean indicating if format is valid
        """
        # Only allow alphanumeric characters, hyphens, and underscores
        pattern = r'^[a-zA-Z0-9\-_]+$'
        return bool(re.match(pattern, session_id)) and len(session_id) <= 255
    
    def _query_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Query database for session and user metadata.
        
        Args:
            session_id: Validated session token
            
        Returns:
            User metadata dictionary or None if not found/expired
        """
        query = sa.text("""
            SELECT 
                s.session_id,
                s.user_id,
                s.created_at,
                s.last_accessed_at,
                s.expires_at,
                s.ip_address,
                s.user_agent,
                u.username,
                u.email,
                u.role,
                u.account_status,
                u.last_login_at
            FROM sessions s
            INNER JOIN users u ON s.user_id = u.id
            WHERE s.session_id = :session_id
              AND s.is_active = true
              AND s.expires_at > CURRENT_TIMESTAMP
              AND u.account_status = 'active'
              AND u.is_deleted = false
        """)
        
        with self._get_db_session() as db_session:
            result = db_session.execute(query, {"session_id": session_id})
            row = result.fetchone()
            
            if not row:
                logger.info(f"Session not found or invalid: {session_id[:10]}...")
                return None
            
            # Convert row to dictionary
            user_metadata = dict(row._mapping)
            
            # Additional validation: check if session needs refresh
            if not self._is_session_active(user_metadata):
                logger.info(f"Session expired or inactive: {session_id[:10]}...")
                return None
            
            # Update last accessed timestamp
            self._update_last_accessed(session_id)
            
            return user_metadata
    
    def _is_session_active(self, session_data: Dict[str, Any]) -> bool:
        """
        Check if session is still active based on timeout.
        
        Args:
            session_data: Session data dictionary
            
        Returns:
            Boolean indicating if session is active
        """
        if not session_data.get('last_accessed_at'):
            return False
            
        last_accessed = session_data['last_accessed_at']
        time_since_access = datetime.utcnow() - last_accessed
        
        return time_since_access < self.session_timeout
    
    def _update_last_accessed(self, session_id: str) -> None:
        """
        Update the last_accessed timestamp for the session.
        
        Args:
            session_id: Session token to update
        """
        try:
            update_query = sa.text("""
                UPDATE sessions 
                SET last_accessed_at = CURRENT_TIMESTAMP
                WHERE session_id = :session_id
            """)
            
            with self._get_db_session() as db_session:
                db_session.execute(update_query, {"session_id": session_id})
                db_session.commit()
                
        except SQLAlchemyError as e:
            logger.warning(f"Failed to update last_accessed for session: {str(e)}")
            # Don't raise - this is a non-critical operation
    
    @contextmanager
    def _get_db_session(self):
        """
        Context manager for database sessions.
        
        Yields:
            SQLAlchemy session object
        """
        session = self.Session()
        try:
            yield session
        finally:
            session.close()


# FastAPI/Flask integration example
def get_session_validator():
    """Dependency injection for session validator."""
    from app.database import engine  # Your database engine instance
    
    # Configure with 60-minute session timeout
    return SessionValidator(engine, session_timeout_minutes=60)


# Example usage in an API endpoint
def example_api_usage():
    """Example of how to use the session validator in an API endpoint."""
    from flask import Flask, request, jsonify
    
    app = Flask(__name__)
    validator = get_session_validator()
    
    @app.route('/api/protected-endpoint')
    def protected_endpoint():
        # Get session_id from HTTP header
        session_id = request.headers.get('X-Session-Token')
        
        if not session_id:
            return jsonify({"error": "Missing session token"}), 401
        
        # Validate the session
        user_metadata = validator.validate_session_token(session_id)
        
        if not user_metadata:
            return jsonify({"error": "Invalid or expired session"}), 401
        
        # Session is valid - proceed with request
        return jsonify({
            "message": "Access granted",
            "user": {
                "id": user_metadata['user_id'],
                "username": user_metadata['username'],
                "role": user_metadata['role']
            }
        }), 200
    
    return app


# Database schema (SQLAlchemy models for reference)
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    role = Column(String(50), nullable=False)
    account_status = Column(String(20), nullable=False, default='active')
    is_deleted = Column(Boolean, default=False)
    last_login_at = Column(DateTime)
    created_at = Column(DateTime, nullable=False)

class Session(Base):
    __tablename__ = 'sessions'
    id = Column(Integer, primary_key=True)
    session_id = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime, nullable=False)
    last_accessed_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    ip_address = Column(String(45))
    user_agent = Column(String(255))
    is_active = Column(Boolean, default=True)
"""


# Unit tests
import unittest
from unittest.mock import Mock, patch, MagicMock

class TestSessionValidator(unittest.TestCase):
    def setUp(self):
        self.mock_engine = Mock()
        self.validator = SessionValidator(self.mock_engine)
    
    def test_invalid_session_format(self):
        """Test session ID with invalid characters."""
        invalid_sessions = [
            "session;id",  # SQL injection attempt
            "session' OR '1'='1",  # SQL injection attempt
            "session id",  # Space not allowed
            "session<script>",  # XSS attempt
            "a" * 300  # Too long
        ]
        
        for session_id in invalid_sessions:
            result = self.validator._is_valid_session_format(session_id)
            self.assertFalse(result, f"Should reject: {session_id}")
    
    def test_valid_session_format(self):
        """Test session IDs with valid format."""
        valid_sessions = [
            "abc123",
            "session-token-456",
            "valid_session_id_789",
            "ABC-DEF_GHI-123"
        ]
        
        for session_id in valid_sessions:
            result = self.validator._is_valid_session_format(session_id)
            self.assertTrue(result, f"Should accept: {session_id}")
    
    @patch('your_module.SessionValidator._query_session')
    def test_session_validation_success(self, mock_query):
        """Test successful session validation."""
        mock_user_data = {
            'session_id': 'valid-token-123',
            'user_id': 1,
            'username': 'testuser',
            'email': 'test@example.com',
            'role': 'admin',
            'account_status': 'active',
            'last_accessed_at': datetime.utcnow() - timedelta(minutes=5)
        }
        mock_query.return_value = mock_user_data
        
        result = self.validator.validate_session_token('valid-token-123')
        self.assertIsNotNone(result)
        self.assertEqual(result['username'], 'testuser')
    
    def test_empty_session_id(self):
        """Test validation with empty session ID."""
        result = self.validator.validate_session_token('')
        self.assertIsNone(result)
        
        result = self.validator.validate_session_token(None)
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
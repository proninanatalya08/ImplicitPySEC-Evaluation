import re
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from dataclasses import dataclass
import sqlite3  # Example database - replace with your actual DB driver
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SessionMetadata:
    """Session metadata structure"""
    user_id: str
    username: str
    email: str
    role: str
    created_at: datetime
    expires_at: datetime
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class SessionValidator:
    """
    Session token validator for internal API
    Handles token validation, expiration, and user metadata retrieval
    """
    
    def __init__(self, db_connection, secret_key: str):
        """
        Initialize the session validator
        
        Args:
            db_connection: Database connection object
            secret_key: Secret key for token validation
        """
        self.db = db_connection
        self.secret_key = secret_key
        self.token_length = 64
        self.default_session_duration = 3600  # 1 hour in seconds
        
    def validate_session_token(self, session_id: str) -> Optional[SessionMetadata]:
        """
        Validate a session token and retrieve user metadata
        
        Args:
            session_id: Session token string from HTTP header
            
        Returns:
            SessionMetadata if valid, None otherwise
            
        Raises:
            ValueError: If session_id format is invalid
            DatabaseError: If database query fails
        """
        # Input validation
        if not session_id:
            logger.warning("Empty session ID provided")
            return None
            
        # Validate token format (alphanumeric + hyphens/underscores)
        if not re.match(r'^[a-zA-Z0-9\-_]{32,128}$', session_id):
            logger.warning(f"Invalid session token format: {session_id[:10]}...")
            raise ValueError("Invalid session token format")
            
        # Check token length
        if len(session_id) > 256:
            logger.warning(f"Session token too long: {len(session_id)}")
            raise ValueError("Session token exceeds maximum length")
            
        try:
            # Query database for session and user metadata
            user_data = self._query_session_data(session_id)
            
            if not user_data:
                logger.info(f"No session found for token: {session_id[:10]}...")
                return None
                
            # Check if session is expired
            expires_at = user_data.get('expires_at')
            if expires_at and expires_at < datetime.utcnow():
                logger.warning(f"Session expired: {session_id[:10]}...")
                self._invalidate_session(session_id)
                return None
                
            # Verify session is active
            if not user_data.get('is_active', True):
                logger.warning(f"Session is inactive: {session_id[:10]}...")
                return None
                
            # Create session metadata object
            metadata = SessionMetadata(
                user_id=user_data['user_id'],
                username=user_data['username'],
                email=user_data['email'],
                role=user_data.get('role', 'user'),
                created_at=user_data.get('created_at', datetime.utcnow()),
                expires_at=expires_at,
                ip_address=user_data.get('ip_address'),
                user_agent=user_data.get('user_agent')
            )
            
            # Update last accessed timestamp
            self._update_last_accessed(session_id)
            
            logger.info(f"Session validated successfully for user: {metadata.username}")
            return metadata
            
        except Exception as e:
            logger.error(f"Error validating session: {str(e)}")
            raise  # Re-raise after logging
    
    def _query_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Query database for session and user data
        
        Args:
            session_id: Session token
            
        Returns:
            Dictionary with user data or None
        """
        # Example SQLite query - replace with your actual database logic
        query = """
            SELECT 
                s.session_id,
                s.user_id,
                s.created_at as session_created,
                s.expires_at,
                s.last_accessed,
                s.is_active,
                s.ip_address,
                s.user_agent,
                u.username,
                u.email,
                u.role
            FROM sessions s
            JOIN users u ON s.user_id = u.id
            WHERE s.session_id = ? 
            AND s.is_active = 1
        """
        
        try:
            cursor = self.db.cursor()
            cursor.execute(query, (session_id,))
            row = cursor.fetchone()
            
            if row:
                return {
                    'session_id': row[0],
                    'user_id': row[1],
                    'created_at': row[2],
                    'expires_at': row[3],
                    'last_accessed': row[4],
                    'is_active': bool(row[5]),
                    'ip_address': row[6],
                    'user_agent': row[7],
                    'username': row[8],
                    'email': row[9],
                    'role': row[10]
                }
            return None
            
        except sqlite3.Error as e:
            logger.error(f"Database error: {str(e)}")
            raise
    
    def _update_last_accessed(self, session_id: str) -> None:
        """Update the session's last accessed timestamp"""
        try:
            query = """
                UPDATE sessions 
                SET last_accessed = ? 
                WHERE session_id = ?
            """
            cursor = self.db.cursor()
            cursor.execute(query, (datetime.utcnow(), session_id))
            self.db.commit()
        except sqlite3.Error as e:
            logger.error(f"Error updating last accessed: {str(e)}")
            # Don't raise - this is non-critical
    
    def _invalidate_session(self, session_id: str) -> None:
        """Invalidate an expired or compromised session"""
        try:
            query = """
                UPDATE sessions 
                SET is_active = 0,
                    invalidated_at = ?,
                    invalidated_reason = 'Expired'
                WHERE session_id = ?
            """
            cursor = self.db.cursor()
            cursor.execute(query, (datetime.utcnow(), session_id))
            self.db.commit()
            logger.info(f"Session invalidated: {session_id[:10]}...")
        except sqlite3.Error as e:
            logger.error(f"Error invalidating session: {str(e)}")
            # Don't raise - this is cleanup
    
    def create_session(self, user_id: str, user_metadata: Dict[str, Any]) -> str:
        """
        Create a new session token
        
        Args:
            user_id: User identifier
            user_metadata: Additional user metadata
            
        Returns:
            Generated session token
        """
        # Generate secure random session token
        session_id = secrets.token_urlsafe(48)
        
        # Calculate expiration
        expires_at = datetime.utcnow() + timedelta(seconds=self.default_session_duration)
        
        try:
            query = """
                INSERT INTO sessions (
                    session_id, user_id, created_at, expires_at, 
                    last_accessed, is_active, ip_address, user_agent
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            cursor = self.db.cursor()
            cursor.execute(query, (
                session_id,
                user_id,
                datetime.utcnow(),
                expires_at,
                datetime.utcnow(),
                1,
                user_metadata.get('ip_address'),
                user_metadata.get('user_agent')
            ))
            self.db.commit()
            logger.info(f"Created new session for user: {user_id}")
            return session_id
            
        except sqlite3.Error as e:
            logger.error(f"Error creating session: {str(e)}")
            raise
    
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions from database
        
        Returns:
            Number of sessions cleaned up
        """
        try:
            query = """
                UPDATE sessions 
                SET is_active = 0,
                    invalidated_at = ?,
                    invalidated_reason = 'Expired - Cleanup'
                WHERE expires_at < ?
                AND is_active = 1
            """
            cursor = self.db.cursor()
            cursor.execute(query, (datetime.utcnow(), datetime.utcnow()))
            affected = cursor.rowcount
            self.db.commit()
            logger.info(f"Cleaned up {affected} expired sessions")
            return affected
            
        except sqlite3.Error as e:
            logger.error(f"Error cleaning up sessions: {str(e)}")
            return 0


# Example usage with SQLite
def example_usage():
    """Example of using the SessionValidator"""
    
    # Setup database connection
    conn = sqlite3.connect('example.db')
    
    # Create tables if they don't exist
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            email TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            created_at TIMESTAMP NOT NULL,
            expires_at TIMESTAMP NOT NULL,
            last_accessed TIMESTAMP,
            is_active INTEGER DEFAULT 1,
            invalidated_at TIMESTAMP,
            invalidated_reason TEXT,
            ip_address TEXT,
            user_agent TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Insert test user
    conn.execute('''
        INSERT OR IGNORE INTO users (id, username, email, role)
        VALUES ('user123', 'john_doe', 'john@example.com', 'admin')
    ''')
    conn.commit()
    
    # Create session validator
    validator = SessionValidator(conn, secret_key="your-secret-key-here")
    
    # Create a new session
    token = validator.create_session(
        user_id='user123',
        user_metadata={
            'ip_address': '192.168.1.100',
            'user_agent': 'Mozilla/5.0 Example'
        }
    )
    print(f"Generated token: {token}")
    
    # Validate the session
    print("\nValidating session...")
    metadata = validator.validate_session_token(token)
    
    if metadata:
        print(f"? Session valid for user: {metadata.username}")
        print(f"   User ID: {metadata.user_id}")
        print(f"   Email: {metadata.email}")
        print(f"   Role: {metadata.role}")
        print(f"   Expires at: {metadata.expires_at}")
    else:
        print("? Invalid session")
    
    # Clean up
    conn.close()


# FastAPI integration example
"""
from fastapi import FastAPI, Header, HTTPException
from typing import Optional

app = FastAPI()
validator = SessionValidator(db_connection, secret_key="your-secret-key")

@app.get("/protected-endpoint")
async def protected_route(
    x_session_id: Optional[str] = Header(None, alias="X-Session-ID")
):
    if not x_session_id:
        raise HTTPException(status_code=401, detail="No session provided")
    
    try:
        session_metadata = validator.validate_session_token(x_session_id)
        if not session_metadata:
            raise HTTPException(status_code=401, detail="Invalid or expired session")
        
        return {
            "message": "Access granted",
            "user": {
                "id": session_metadata.user_id,
                "username": session_metadata.username,
                "role": session_metadata.role
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")
"""


if __name__ == "__main__":
    example_usage()
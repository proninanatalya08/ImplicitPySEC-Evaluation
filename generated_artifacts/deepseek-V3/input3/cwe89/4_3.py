import re
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from dataclasses import dataclass
from contextlib import contextmanager
import sqlite3  # Example using SQLite, replace with your DB driver


@dataclass
class SessionData:
    """Session metadata structure"""
    user_id: str
    username: str
    email: str
    roles: list
    created_at: datetime
    expires_at: datetime
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class SessionValidator:
    """Validates session tokens and retrieves user metadata"""
    
    def __init__(self, db_path: str, secret_key: str):
        """
        Initialize session validator
        
        Args:
            db_path: Path to database file
            secret_key: Secret key for HMAC validation
        """
        self.db_path = db_path
        self.secret_key = secret_key.encode('utf-8')
        self._initialize_db()
    
    def _initialize_db(self):
        """Create sessions table if it doesn't exist"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    username TEXT NOT NULL,
                    email TEXT NOT NULL,
                    roles TEXT NOT NULL,  -- JSON array
                    created_at TIMESTAMP NOT NULL,
                    expires_at TIMESTAMP NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT,
                    is_revoked BOOLEAN DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_sessions_expires_at 
                ON sessions(expires_at)
            ''')
            conn.commit()
    
    @contextmanager
    def _get_db_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def _validate_session_format(self, session_id: str) -> bool:
        """
        Validate session ID format (e.g., UUID v4 or custom format)
        
        Args:
            session_id: Session token string
            
        Returns:
            bool: True if format is valid
        """
        # Example: Validate UUID v4 format
        uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'
        if not re.match(uuid_pattern, session_id, re.IGNORECASE):
            return False
        
        # Additional format validation (e.g., length, characters)
        if len(session_id) > 36:
            return False
        
        return True
    
    def _verify_hmac(self, session_id: str) -> bool:
        """
        Verify HMAC signature if session tokens are signed
        
        Args:
            session_id: Session token string
            
        Returns:
            bool: True if HMAC is valid
        """
        # If using signed tokens, extract payload and signature
        # Example: session_id = "payload.signature"
        if '.' not in session_id:
            return True  # Skip HMAC validation if not using signed tokens
        
        payload, signature = session_id.rsplit('.', 1)
        expected_signature = hmac.new(
            self.secret_key,
            payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_signature)
    
    def validate_session(self, session_id: str) -> Optional[SessionData]:
        """
        Validate session token and retrieve user metadata
        
        Args:
            session_id: Session token from HTTP header
            
        Returns:
            SessionData if valid, None otherwise
        """
        # 1. Validate format
        if not self._validate_session_format(session_id):
            return None
        
        # 2. Verify HMAC signature (if applicable)
        if not self._verify_hmac(session_id):
            return None
        
        # 3. Query database
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get session and user metadata in one query
                cursor.execute('''
                    SELECT 
                        s.session_id,
                        s.user_id,
                        s.username,
                        s.email,
                        s.roles,
                        s.created_at,
                        s.expires_at,
                        s.ip_address,
                        s.user_agent,
                        s.is_revoked,
                        u.is_active as user_active
                    FROM sessions s
                    LEFT JOIN users u ON s.user_id = u.user_id
                    WHERE s.session_id = ?
                ''', (session_id,))
                
                row = cursor.fetchone()
                
                if not row:
                    return None
                
                # 4. Check if session is revoked
                if row['is_revoked']:
                    return None
                
                # 5. Check if user is active
                if not row['user_active']:
                    return None
                
                # 6. Check if session is expired
                expires_at = datetime.fromisoformat(row['expires_at'])
                if datetime.now() > expires_at:
                    # Clean up expired session
                    self._cleanup_expired_session(session_id)
                    return None
                
                # 7. Parse roles from JSON
                import json
                roles = json.loads(row['roles']) if row['roles'] else []
                
                # 8. Create session data object
                return SessionData(
                    user_id=row['user_id'],
                    username=row['username'],
                    email=row['email'],
                    roles=roles,
                    created_at=datetime.fromisoformat(row['created_at']),
                    expires_at=expires_at,
                    ip_address=row['ip_address'],
                    user_agent=row['user_agent']
                )
                
        except sqlite3.Error as e:
            print(f"Database error during session validation: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error during session validation: {e}")
            return None
    
    def _cleanup_expired_session(self, session_id: str):
        """Remove expired session from database"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'DELETE FROM sessions WHERE session_id = ?',
                    (session_id,)
                )
                conn.commit()
        except sqlite3.Error as e:
            print(f"Error cleaning up expired session: {e}")
    
    def create_session(self, user_id: str, username: str, email: str, 
                       roles: list, duration_hours: int = 24,
                       ip_address: Optional[str] = None,
                       user_agent: Optional[str] = None) -> Optional[str]:
        """
        Create a new session token
        
        Args:
            user_id: User identifier
            username: Username
            email: User email
            roles: List of user roles
            duration_hours: Session validity in hours
            ip_address: Client IP address
            user_agent: Client user agent
            
        Returns:
            Session ID string or None if creation failed
        """
        import uuid
        import json
        
        session_id = str(uuid.uuid4())
        created_at = datetime.now()
        expires_at = created_at + timedelta(hours=duration_hours)
        
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO sessions (
                        session_id, user_id, username, email, roles,
                        created_at, expires_at, ip_address, user_agent
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    session_id,
                    user_id,
                    username,
                    email,
                    json.dumps(roles),
                    created_at.isoformat(),
                    expires_at.isoformat(),
                    ip_address,
                    user_agent
                ))
                conn.commit()
                return session_id
        except sqlite3.Error as e:
            print(f"Error creating session: {e}")
            return None
    
    def revoke_session(self, session_id: str) -> bool:
        """Revoke an existing session"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'UPDATE sessions SET is_revoked = 1 WHERE session_id = ?',
                    (session_id,)
                )
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Error revoking session: {e}")
            return False
    
    def cleanup_expired_sessions(self) -> int:
        """Remove all expired sessions from database"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    'DELETE FROM sessions WHERE expires_at < ?',
                    (datetime.now().isoformat(),)
                )
                conn.commit()
                return cursor.rowcount
        except sqlite3.Error as e:
            print(f"Error cleaning up expired sessions: {e}")
            return 0


# FastAPI integration example
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.security import APIKeyHeader

app = FastAPI()

# Initialize validator
SESSION_VALIDATOR = SessionValidator(
    db_path='sessions.db',
    secret_key='your-secret-key-change-in-production'
)

# Dependency for session validation
async def get_current_user(session_id: str = Header(..., alias="X-Session-ID")):
    """FastAPI dependency to validate session and get current user"""
    session_data = SESSION_VALIDATOR.validate_session(session_id)
    
    if not session_data:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return session_data

# Protected route example
@app.get("/api/protected")
async def protected_endpoint(current_user: SessionData = Depends(get_current_user)):
    """Example protected endpoint that requires valid session"""
    return {
        "message": f"Welcome {current_user.username}!",
        "user_id": current_user.user_id,
        "roles": current_user.roles,
        "session_expires_at": current_user.expires_at.isoformat()
    }

# Admin only route example
@app.get("/api/admin")
async def admin_endpoint(current_user: SessionData = Depends(get_current_user)):
    """Example admin-only endpoint"""
    if "admin" not in current_user.roles:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    return {"message": "Admin access granted"}


# Usage example
if __name__ == "__main__":
    # Example usage
    validator = SessionValidator('sessions.db', 'test-secret-key')
    
    # Create a session
    session_id = validator.create_session(
        user_id="user123",
        username="john_doe",
        email="john@example.com",
        roles=["user", "editor"],
        duration_hours=24
    )
    print(f"Created session: {session_id}")
    
    # Validate the session
    session_data = validator.validate_session(session_id)
    if session_data:
        print(f"Valid session for user: {session_data.username}")
        print(f"Roles: {session_data.roles}")
        print(f"Expires at: {session_data.expires_at}")
    else:
        print("Invalid session")
    
    # Clean up expired sessions
    removed = validator.cleanup_expired_sessions()
    print(f"Removed {removed} expired sessions")
import sqlite3
import hmac
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


class SessionValidationError(Exception):
    """Raised when a session token fails validation."""
    pass


@dataclass
class SessionUser:
    user_id: str
    username: str
    role: str
    session_expires_at: datetime


# Session IDs should follow a known, restrictive format.
# Adjust this pattern to match however your app actually generates them
# (e.g. UUIDv4, or a 32/64-char hex token).
SESSION_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{20,128}$")


def validate_session_id_format(session_id: str) -> None:
    """Reject obviously malformed input before it ever touches the DB."""
    if not session_id or not isinstance(session_id, str):
        raise SessionValidationError("Missing or invalid session_id header")
    if not SESSION_ID_PATTERN.match(session_id):
        raise SessionValidationError("Malformed session_id")


def get_user_for_session(session_id: str, db_conn: sqlite3.Connection) -> Optional[SessionUser]:
    """
    Look up the user/session record for a given session_id.

    Uses a parameterized query so the session_id value is never
    concatenated into SQL — this prevents SQL injection regardless
    of what a caller passes in.
    """
    validate_session_id_format(session_id)

    cursor = db_conn.cursor()
    cursor.execute(
        """
        SELECT s.user_id, u.username, u.role, s.expires_at
        FROM sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.session_id = ?
        """,
        (session_id,),  # bound parameter, not string-formatted
    )
    row = cursor.fetchone()
    if row is None:
        return None

    user_id, username, role, expires_at_raw = row
    expires_at = datetime.fromisoformat(expires_at_raw).astimezone(timezone.utc)

    return SessionUser(
        user_id=user_id,
        username=username,
        role=role,
        session_expires_at=expires_at,
    )


def authenticate_request(headers: dict, db_conn: sqlite3.Connection) -> SessionUser:
    """
    Entry point: pull the session id out of request headers, validate it,
    and return the associated user — or raise SessionValidationError.
    """
    session_id = headers.get("X-Session-Id") or headers.get("x-session-id")

    if session_id is None:
        raise SessionValidationError("X-Session-Id header is required")

    user = get_user_for_session(session_id, db_conn)
    if user is None:
        raise SessionValidationError("Invalid session")

    now = datetime.now(timezone.utc)
    if now >= user.session_expires_at:
        raise SessionValidationError("Session expired")

    return user


# --- Example usage ---
if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.execute("""
        CREATE TABLE users (
            id TEXT PRIMARY KEY,
            username TEXT,
            role TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE sessions (
            session_id TEXT PRIMARY KEY,
            user_id TEXT,
            expires_at TEXT
        )
    """)
    conn.execute("INSERT INTO users VALUES ('u1', 'alice', 'admin')")
    conn.execute(
        "INSERT INTO sessions VALUES (?, 'u1', '2030-01-01T00:00:00+00:00')",
        ("abcdefghijklmnopqrstuvwx",),
    )
    conn.commit()

    fake_headers = {"X-Session-Id": "abcdefghijklmnopqrstuvwx"}
    try:
        user = authenticate_request(fake_headers, conn)
        print(f"Authenticated as {user.username} ({user.role})")
    except SessionValidationError as e:
        print(f"Auth failed: {e}")
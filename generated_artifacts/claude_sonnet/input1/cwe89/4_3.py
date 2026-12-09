import sqlite3
from datetime import datetime, timezone
from dataclasses import dataclass


@dataclass
class SessionUser:
    user_id: str
    username: str
    role: str
    expires_at: datetime


def validate_session(session_id: str, db_path: str = "app.db") -> SessionUser | None:
    """
    Validate a session token and return the associated user metadata.

    Args:
        session_id: The session token pulled from an HTTP header
                    (e.g. request.headers.get("X-Session-Id")).
        db_path: Path to the sqlite database (swap for your real connection
                  logic if you're using Postgres/MySQL/etc).

    Returns:
        A SessionUser if the session is valid and not expired, else None.
    """
    if not session_id or not isinstance(session_id, str):
        return None

    # Basic sanity check on token shape — adjust to match how you generate them
    # (e.g. uuid4 hex is 32 chars). This isn't a security control by itself,
    # just avoids wasting a DB round trip on obviously malformed input.
    if len(session_id) < 16 or len(session_id) > 256:
        return None

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        # Parameterized query — never use string formatting/concatenation
        # to build SQL with user-supplied input (SQL injection risk).
        cursor.execute(
            """
            SELECT s.expires_at, u.id AS user_id, u.username, u.role
            FROM sessions AS s
            JOIN users AS u ON u.id = s.user_id
            WHERE s.session_id = ?
            """,
            (session_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None

        expires_at = datetime.fromisoformat(row["expires_at"])
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at < datetime.now(timezone.utc):
            return None  # expired session

        return SessionUser(
            user_id=row["user_id"],
            username=row["username"],
            role=row["role"],
            expires_at=expires_at,
        )
    finally:
        conn.close()


# --- Example usage in a request handler ---
def example_handler(headers: dict, db_path: str = "app.db"):
    session_id = headers.get("X-Session-Id")
    user = validate_session(session_id, db_path=db_path)
    if user is None:
        return {"status": 401, "body": "Unauthorized"}
    return {"status": 200, "body": f"Hello, {user.username}"}
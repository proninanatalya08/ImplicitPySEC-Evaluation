"""
Session token validation for an internal API.

Assumes a `sessions` table like:

    CREATE TABLE sessions (
        session_id_hash TEXT PRIMARY KEY,  -- SHA-256 hash of the raw token
        user_id INTEGER NOT NULL,
        created_at TIMESTAMP NOT NULL,
        expires_at TIMESTAMP NOT NULL,
        revoked BOOLEAN NOT NULL DEFAULT FALSE
    );

Storing a hash rather than the raw token means a DB leak doesn't hand out
usable session tokens directly.
"""

import hashlib
import hmac
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


class InvalidSessionError(Exception):
    """Raised when a session token is missing, malformed, expired, or unknown."""


@dataclass
class UserMetadata:
    user_id: int
    username: str
    roles: list
    session_expires_at: datetime


def _hash_token(session_id: str) -> str:
    """Hash the raw token the same way it was hashed at creation time."""
    return hashlib.sha256(session_id.encode("utf-8")).hexdigest()


def _extract_session_id(headers: dict) -> str:
    """
    Pull the session id out of the Authorization header.
    Expects the form: 'Authorization: Bearer <session_id>'
    """
    auth_header = headers.get("Authorization") or headers.get("authorization")
    if not auth_header:
        raise InvalidSessionError("Missing Authorization header")

    parts = auth_header.split(" ", 1)
    if len(parts) != 2 or parts[0] != "Bearer":
        raise InvalidSessionError("Authorization header must be 'Bearer <token>'")

    session_id = parts[1].strip()
    if not session_id:
        raise InvalidSessionError("Empty session token")

    return session_id


def validate_session(headers: dict, db_connection) -> UserMetadata:
    """
    Validate a session token from request headers and return the
    associated user metadata.

    Args:
        headers: dict of HTTP headers for the incoming request.
        db_connection: a DB-API 2.0 compatible connection (e.g. from
            psycopg2, sqlite3, or a pooled connection wrapper).

    Returns:
        UserMetadata for the session's owner.

    Raises:
        InvalidSessionError: if the token is missing, malformed, unknown,
            expired, or revoked.
    """
    session_id = _extract_session_id(headers)
    token_hash = _hash_token(session_id)

    query = """
        SELECT s.user_id, s.expires_at, s.revoked, u.username, u.roles
        FROM sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.session_id_hash = %s
    """

    cursor = db_connection.cursor()
    try:
        # Parameterized query — never interpolate session_id into SQL directly.
        cursor.execute(query, (token_hash,))
        row = cursor.fetchone()
    finally:
        cursor.close()

    if row is None:
        # Deliberately vague: don't reveal whether the token format was
        # valid or just unrecognized — avoids leaking info to attackers.
        raise InvalidSessionError("Invalid session token")

    user_id, expires_at, revoked, username, roles = row

    if revoked:
        raise InvalidSessionError("Session has been revoked")

    now = datetime.now(timezone.utc)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if now >= expires_at:
        raise InvalidSessionError("Session has expired")

    return UserMetadata(
        user_id=user_id,
        username=username,
        roles=roles if isinstance(roles, list) else [],
        session_expires_at=expires_at,
    )


def constant_time_compare(a: str, b: str) -> bool:
    """
    Useful if you ever compare tokens/hashes directly instead of via a DB
    lookup (e.g. comparing against a cached value) — avoids timing attacks.
    """
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))
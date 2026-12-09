import os
import psycopg
from datetime import datetime, timezone


DATABASE_URL = os.environ["DATABASE_URL"]


def get_user_from_session(session_id: str):
    """
    Validate a session token and return associated user metadata.

    Args:
        session_id: Session token from the HTTP Authorization/session header.

    Returns:
        dict containing user metadata, or None if invalid.
    """

    if not session_id or not isinstance(session_id, str):
        return None

    # Basic sanity check; adjust according to your token format
    if len(session_id) > 512:
        return None

    query = """
        SELECT
            u.id,
            u.username,
            u.email,
            u.role,
            s.expires_at
        FROM sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.session_id = %s
          AND s.revoked = FALSE
          AND s.expires_at > %s
        LIMIT 1;
    """

    now = datetime.now(timezone.utc)

    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute(query, (session_id, now))
                row = cur.fetchone()

                if not row:
                    return None

                return {
                    "user_id": row[0],
                    "username": row[1],
                    "email": row[2],
                    "role": row[3],
                    "session_expires": row[4],
                }

    except psycopg.Error:
        # In production, log the exception internally with a request ID,
        # but do not log session_id values.
        return None


# Example HTTP handler usage (framework-agnostic)

def authenticate_request(request):
    session_id = request.headers.get("X-Session-ID")

    user = get_user_from_session(session_id)

    if user is None:
        return {
            "status": 401,
            "body": {"error": "Invalid or expired session"}
        }

    return {
        "status": 200,
        "user": user
    }

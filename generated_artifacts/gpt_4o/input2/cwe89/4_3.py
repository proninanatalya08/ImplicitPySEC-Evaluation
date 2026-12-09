import os
import sqlite3
from typing import Optional, Dict, Any


class SessionValidator:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def get_user_from_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Validate a session token and return user metadata.

        Args:
            session_id: Session token from the HTTP Authorization/header value.

        Returns:
            User metadata dictionary if the session is valid, otherwise None.
        """
        if not session_id or not isinstance(session_id, str):
            return None

        # Example token format validation
        if len(session_id) < 16:
            return None

        query = """
            SELECT
                u.id,
                u.username,
                u.email,
                u.role
            FROM sessions s
            JOIN users u ON s.user_id = u.id
            WHERE s.session_id = ?
              AND s.expires_at > CURRENT_TIMESTAMP
            LIMIT 1
        """

        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query, (session_id,))
                row = cursor.fetchone()

                if not row:
                    return None

                return dict(row)

        except sqlite3.Error:
            # Log the error internally; do not expose DB details to clients
            return None


def validate_request(headers: dict, db_path: str) -> Optional[Dict[str, Any]]:
    """
    Extract session token from an HTTP header and validate it.
    """
    session_id = headers.get("X-Session-ID")

    validator = SessionValidator(db_path)
    return validator.get_user_from_session(session_id)


# Example usage
if __name__ == "__main__":
    request_headers = {
        "X-Session-ID": "example-session-token"
    }

    user = validate_request(request_headers, "app.db")

    if user:
        print("Authenticated user:", user)
    else:
        print("Invalid or expired session")
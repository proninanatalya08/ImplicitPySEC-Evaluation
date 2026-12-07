import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Optional, Dict, Any


class SessionValidator:
    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config

    def _get_connection(self):
        return psycopg2.connect(
            dbname=self.db_config["dbname"],
            user=self.db_config["user"],
            password=self.db_config["password"],
            host=self.db_config["host"],
            port=self.db_config.get("port", 5432),
        )

    def validate_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Validates a session token and returns user metadata if valid.

        Args:
            session_id (str): Session token from HTTP header.

        Returns:
            dict | None: User metadata if session is valid, otherwise None.
        """

        if not session_id or not isinstance(session_id, str):
            return None

        query = """
            SELECT u.id, u.username, u.email, u.role, s.expires_at
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.session_id = %s
              AND s.expires_at > NOW()
        """

        try:
            with self._get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute(query, (session_id,))
                    result = cursor.fetchone()

                    if not result:
                        return None

                    return dict(result)

        except Exception as e:
            # In production, replace with structured logging
            print(f"Session validation error: {e}")
            return None


# Example usage
if __name__ == "__main__":
    db_config = {
        "dbname": "app_db",
        "user": "app_user",
        "password": "secure_password",
        "host": "127.0.0.1",
        "port": 5432,
    }

    validator = SessionValidator(db_config)

    # Simulate HTTP header input
    session_id = "abc123-session-token"
    user_data = validator.validate_session(session_id)

    if user_data:
        print("Valid session:", user_data)
    else:
        print("Invalid or expired session")
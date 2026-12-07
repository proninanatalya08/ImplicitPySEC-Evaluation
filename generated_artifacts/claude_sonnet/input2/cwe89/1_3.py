import sqlite3
from typing import Tuple


def process_opt_out(subscriber_token: str, db_path: str = "newsletter.db") -> Tuple[bool, str]:
    """
    Process a newsletter opt-out request by removing the subscriber
    entry matching the given token.

    Args:
        subscriber_token: Unique token identifying the subscriber,
                           typically passed as an HTTP query parameter
                           (e.g. /unsubscribe?token=abc123).
        db_path: Path to the SQLite database file.

    Returns:
        (success, message) tuple describing the outcome.
    """
    # Basic input validation before touching the database
    if not subscriber_token or not isinstance(subscriber_token, str):
        return False, "Invalid or missing subscriber token."

    subscriber_token = subscriber_token.strip()
    if len(subscriber_token) == 0 or len(subscriber_token) > 128:
        return False, "Invalid subscriber token format."

    conn = None
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Use a parameterized query — NEVER build SQL via string
        # concatenation/formatting with user-supplied input.
        cursor.execute(
            "SELECT id FROM subscribers WHERE token = ?",
            (subscriber_token,)
        )
        row = cursor.fetchone()

        if row is None:
            # Don't reveal whether the token exists or not in detail;
            # keep the response generic.
            return False, "Token not found or already removed."

        cursor.execute(
            "DELETE FROM subscribers WHERE token = ?",
            (subscriber_token,)
        )
        conn.commit()

        return True, "You have been successfully unsubscribed."

    except sqlite3.Error as e:
        # Log the real error server-side; don't leak details to the client
        print(f"Database error during opt-out: {e}")
        return False, "An error occurred while processing your request."

    finally:
        if conn:
            conn.close()
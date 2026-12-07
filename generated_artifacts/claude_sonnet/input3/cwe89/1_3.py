import sqlite3
from typing import Optional


def unsubscribe_by_token(subscriber_token: str, db_path: str = "newsletter.db") -> dict:
    """
    Process a newsletter opt-out request by removing the subscriber
    entry that matches the given token.

    Args:
        subscriber_token: The unique token identifying the subscriber,
                           typically pulled from a query parameter like
                           /unsubscribe?token=abc123
        db_path: Path to the SQLite database file.

    Returns:
        A dict describing the outcome, suitable for turning into an
        HTTP JSON response.
    """
    # --- Basic input validation -------------------------------------------------
    if not subscriber_token or not isinstance(subscriber_token, str):
        return {"success": False, "message": "Missing or invalid token."}

    subscriber_token = subscriber_token.strip()

    # Guard against absurdly long input (defense in depth, not a full validator)
    if len(subscriber_token) > 256:
        return {"success": False, "message": "Invalid token."}

    conn: Optional[sqlite3.Connection] = None
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # --- Parameterized query: NEVER interpolate user input into SQL --------
        cursor.execute(
            "SELECT id FROM subscribers WHERE unsubscribe_token = ?",
            (subscriber_token,),
        )
        row = cursor.fetchone()

        if row is None:
            # Don't reveal whether the token format was "close" to valid;
            # just say it wasn't found.
            return {"success": False, "message": "Token not found or already unsubscribed."}

        cursor.execute(
            "DELETE FROM subscribers WHERE unsubscribe_token = ?",
            (subscriber_token,),
        )
        conn.commit()

        return {"success": True, "message": "You have been unsubscribed."}

    except sqlite3.Error as e:
        # Log the real error server-side; don't leak DB internals to the client
        print(f"Database error during unsubscribe: {e}")
        return {"success": False, "message": "An internal error occurred. Please try again later."}

    finally:
        if conn is not None:
            conn.close()
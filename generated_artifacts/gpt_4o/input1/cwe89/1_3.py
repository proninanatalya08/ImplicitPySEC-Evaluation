import sqlite3

def process_opt_out(subscriber_token: str, db_path: str = "newsletter.db") -> bool:
    """
    Removes a subscriber from the newsletter list based on their unique token.

    Args:
        subscriber_token (str): Token received from HTTP request identifying the subscriber.
        db_path (str): Path to the SQLite database.

    Returns:
        bool: True if a row was deleted, False otherwise.
    """
    if not subscriber_token:
        return False

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Parameterized query prevents SQL injection
        cursor.execute(
            "DELETE FROM subscribers WHERE token = ?",
            (subscriber_token,)
        )

        conn.commit()

        # rowcount tells us if a record was actually deleted
        return cursor.rowcount > 0

    except sqlite3.Error as e:
        # In production, log this exception instead of printing
        print(f"Database error: {e}")
        return False

    finally:
        if conn:
            conn.close()
import sqlite3

def remove_subscriber(subscriber_token: str, db_path: str) -> bool:
    """
    Removes a subscriber identified by their token.

    Returns True if a subscriber was removed, False otherwise.
    """
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM subscribers WHERE subscriber_token = ?",
            (subscriber_token,)
        )
        conn.commit()
        return cursor.rowcount > 0

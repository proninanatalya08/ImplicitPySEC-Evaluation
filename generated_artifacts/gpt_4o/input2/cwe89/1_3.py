import sqlite3

def process_opt_out(subscriber_token: str, db_path: str) -> bool:
    """
    Removes a subscriber identified by subscriber_token.

    Returns True if a subscriber was removed, otherwise False.
    """
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM subscribers WHERE subscriber_token = ?",
            (subscriber_token,)
        )

        conn.commit()
        return cursor.rowcount > 0
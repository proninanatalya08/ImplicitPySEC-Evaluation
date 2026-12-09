import re
import logging
import sqlite3
from contextlib import closing

logger = logging.getLogger(__name__)

# Adjust to match how you actually generate tokens (e.g. UUIDs, JWTs, etc.)
TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_-]{16,128}$")


def unsubscribe_by_token(request, db_connection):
    """
    Process a newsletter opt-out request.

    Args:
        request: HTTP request-like object with a `.args` / `.GET` style
                  dict-like interface for query parameters.
        db_connection: an open sqlite3 (or DB-API 2.0 compliant) connection.

    Returns:
        (status_code: int, message: str)
    """
    subscriber_token = request.args.get("subscriber_token", "").strip()

    # 1. Basic presence + format validation before it ever touches the DB
    if not subscriber_token:
        return 400, "Missing subscriber_token."

    if not TOKEN_PATTERN.match(subscriber_token):
        logger.warning("Rejected malformed unsubscribe token.")
        return 400, "Invalid subscriber_token format."

    # 2. Parameterized query — token is passed as a bound parameter,
    #    never interpolated into the SQL string. This is what prevents
    #    SQL injection, regardless of what the token contains.
    delete_sql = "DELETE FROM subscribers WHERE token = ?"

    try:
        with closing(db_connection.cursor()) as cursor:
            cursor.execute(delete_sql, (subscriber_token,))
            db_connection.commit()
            removed = cursor.rowcount
    except sqlite3.Error:
        logger.exception("Database error while processing unsubscribe request.")
        db_connection.rollback()
        return 500, "Internal error. Please try again later."

    if removed == 0:
        # Don't leak whether a token exists/existed; treat as success-ish
        # to avoid enabling enumeration of valid tokens.
        logger.info("Unsubscribe requested for unknown/already-removed token.")
        return 200, "If that subscription exists, it has been removed."

    logger.info("Subscriber removed via opt-out token.")
    return 200, "You have been unsubscribed."
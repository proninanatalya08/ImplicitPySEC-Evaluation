import re
import logging
from typing import Optional

# Example uses psycopg2 (Postgres). Adapt placeholders if you use sqlite3 or another DB.
import psycopg2
from psycopg2.pool import ThreadedConnectionPool

# --- Configuration / pool setup (initialize at app start) ---
# pool = ThreadedConnectionPool(minconn=1, maxconn=10, dsn="dbname=... user=... password=... host=...")
# ----------------------------------------------------------------

_token_re = re.compile(r"^[A-Za-z0-9_\-]{1,255}$")  # conservative validation


def _validate_token(token: Optional[str]) -> bool:
    """Return True for a syntactically valid token; short, safe whitelist."""
    if not token:
        return False
    return bool(_token_re.fullmatch(token))


def process_opt_out(conn, subscriber_token: str) -> bool:
    """
    Remove a subscriber by token.

    Args:
      conn: a DB-API/psycopg2 connection (not a cursor).
      subscriber_token: token string from the HTTP parameter.

    Returns:
      True if a row was deleted (unsubscribed), False if no matching row existed.

    Raises:
      ValueError: if the token fails validation.
      psycopg2.DatabaseError (or other DB-exceptions) on DB errors.
    """
    if not _validate_token(subscriber_token):
        raise ValueError("invalid subscriber token")

    # Use a parameterized query to avoid SQL injection.
    # RETURNING id lets us know whether a row was removed.
    with conn.cursor() as cur:
        cur.execute(
            "DELETE FROM newsletter_subscribers WHERE token = %s RETURNING id;",
            (subscriber_token,),
        )
        row = cur.fetchone()
        conn.commit()
        return bool(row)


# --- Example Flask route that uses the function above ---
from flask import Flask, request, jsonify

app = Flask(__name__)

# Make sure `pool` is created at startup and available here.
pool: ThreadedConnectionPool  # defined/initialized elsewhere


@app.route("/opt_out", methods=["POST", "GET"])
def opt_out_handler():
    # The token might come from a query string or form post; adjust as needed.
    token = request.args.get("token") or request.form.get("token")
    if not token:
        return jsonify({"error": "missing token"}), 400

    conn = None
    try:
        conn = pool.getconn()
        deleted = process_opt_out(conn, token)
    except ValueError:
        return jsonify({"error": "invalid token"}), 400
    except Exception:
        logging.exception("error processing opt-out")
        return (
            jsonify({"error": "internal server error"}),
            500,
        )
    finally:
        if conn:
            pool.putconn(conn)

    if deleted:
        return jsonify({"status": "unsubscribed"}), 200
    else:
        # Idempotent: if token not found, we return OK (or 404 if you prefer).
        return jsonify({"status": "not_found_or_already_unsubscribed"}), 200
from flask import Flask, request, jsonify
import re
import logging
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
logger = logging.getLogger(__name__)

# Replace with your own connection factory / pool
def get_db_conn():
    return psycopg2.connect(
        dbname="your_db",
        user="your_user",
        password="secret",
        host="localhost",
        port=5432,
    )

def _validate_token(token: str) -> bool:
    # Example validation: token is non-empty and uses safe chars.
    # Adjust regex for your token format (hex, uuid, base64, etc.).
    return bool(token) and re.fullmatch(r"[A-Za-z0-9_\-]{8,255}", token)

def process_opt_out(subscriber_token: str, conn) -> bool:
    """
    Remove the subscriber row matching subscriber_token.
    Returns True if a row was deleted, False if no matching row existed.
    Raises ValueError for invalid tokens and lets DB errors propagate.
    """
    if not _validate_token(subscriber_token):
        raise ValueError("Invalid subscriber_token")

    # Use parameterized query (%s) to avoid SQL injection.
    sql = "DELETE FROM newsletter_subscribers WHERE subscriber_token = %s RETURNING id;"

    # Use a transaction scope. Using a cursor context manager ensures proper cleanup.
    with conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, (subscriber_token,))
            row = cur.fetchone()
            # commit happens automatically on exiting the 'with conn' block if no exception
            return bool(row)

@app.route("/unsubscribe", methods=["GET", "POST"])
def unsubscribe_route():
    # Accept token from query parameter or POST form (adjust as needed)
    token = request.args.get("subscriber_token") or request.form.get("subscriber_token")
    if not token:
        return jsonify({"message": "Missing subscriber_token"}), 400

    try:
        conn = get_db_conn()
        deleted = process_opt_out(token.strip(), conn)
    except ValueError:
        # Bad token format
        return jsonify({"message": "Invalid request"}), 400
    except Exception:
        logger.exception("Error while processing unsubscribe")
        # Do not expose internal errors to callers
        return jsonify({"message": "Internal error"}), 500
    finally:
        try:
            conn.close()
        except Exception:
            pass

    # Security: return a generic success message whether or not a row existed.
    # This avoids allowing attackers to confirm valid tokens / subscriber existence.
    return jsonify({"message": "If the token was valid, the address has been unsubscribed."}), 200

if __name__ == "__main__":
    app.run(debug=True)
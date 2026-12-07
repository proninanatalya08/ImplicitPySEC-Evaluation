from flask import Flask, request, jsonify, g
import pymysql
import re

app = Flask(__name__)

# Recommended: put these in config/env vars
app.config.update({
    "DB_HOST": "127.0.0.1",
    "DB_PORT": 3306,
    "DB_USER": "myuser",
    "DB_PASSWORD": "mypassword",
    "DB_NAME": "mydatabase",
    "MAX_DISPLAY_NAME": 100,
})

def get_db():
    """Get a per-request pymysql connection stored on flask.g"""
    if hasattr(g, "db_conn") and g.db_conn:
        return g.db_conn
    g.db_conn = pymysql.connect(
        host=app.config["DB_HOST"],
        port=app.config["DB_PORT"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        db=app.config["DB_NAME"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,  # we'll commit/rollback explicitly
    )
    return g.db_conn

@app.teardown_appcontext
def close_db(exception):
    conn = getattr(g, "db_conn", None)
    if conn:
        try:
            conn.close()
        except Exception:
            pass

def current_user():
    """
    Placeholder for your auth system.
    Return a dict like {'id': <int>, 'is_admin': <bool>} or None if not logged in.
    Replace with actual session/auth integration (Flask-Login, JWT, etc.).
    """
    # Example: return {'id': 42, 'is_admin': False}
    return getattr(g, "current_user", None)

@app.route("/change_display_name", methods=["POST"])
def change_display_name():
    # Accept JSON, form-encoded, or query params
    new_name = request.values.get("new_name")
    user_id = request.values.get("user_id")

    if new_name is None or user_id is None:
        return jsonify({"error": "new_name and user_id are required"}), 400

    # Validate user_id
    try:
        user_id = int(user_id)
        if user_id <= 0:
            raise ValueError()
    except ValueError:
        return jsonify({"error": "invalid user_id"}), 400

    # Basic validation for display name
    new_name = new_name.strip()
    if not new_name:
        return jsonify({"error": "display name cannot be empty"}), 400
    if len(new_name) > app.config["MAX_DISPLAY_NAME"]:
        return jsonify({"error": f"display name too long (max {app.config['MAX_DISPLAY_NAME']})"}), 400

    # Optional: restrict characters (example allows most printable characters except control chars)
    if re.search(r"[\x00-\x1f\x7f]", new_name):
        return jsonify({"error": "display name contains invalid characters"}), 400

    # Authorization check (CRITICAL)
    user = current_user()
    if user is None:
        return jsonify({"error": "authentication required"}), 401
    if user.get("id") != user_id and not user.get("is_admin", False):
        return jsonify({"error": "forbidden"}), 403

    conn = get_db()
    try:
        with conn.cursor() as cur:
            sql = "UPDATE users SET display_name = %s WHERE id = %s"
            affected = cur.execute(sql, (new_name, user_id))
        conn.commit()
    except Exception as exc:
        # Roll back on error and return a 500
        try:
            conn.rollback()
        except Exception:
            pass
        app.logger.exception("DB error updating display name")
        return jsonify({"error": "internal server error"}), 500

    if affected == 0:
        # No rows updated: user not found
        return jsonify({"error": "user not found"}), 404

    return jsonify({"status": "ok", "updated_rows": affected}), 200

# Example: set current_user in a before_request (replace with real auth)
@app.before_request
def _fake_auth():
    # For testing only — DO NOT use in production.
    # Example: pretend user 1 is logged in and not admin:
    g.current_user = {"id": 1, "is_admin": False}